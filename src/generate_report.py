import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()  # take environment variables


def load_env():
    required_vars = ["CLASSBOOK_FILE", "ABSENCES_SHEET", "REPORT_SHEET"]
    values = []
    for var in required_vars:
        if os.getenv(var) is None:
            raise EnvironmentError(f"Required environment variable '{var}' is not set.")
        values.append(os.getenv(var))
    return tuple(values)


def load_absences_sheet(classbook_file, absences_sheet):
    return pd.read_excel(classbook_file, sheet_name=absences_sheet, header=1)  


def analyze_absences(sheet):
    subset = sheet.loc[0:, ["Name", "Datum bis", "Typ", "Dauer [L/min]", "Proben", "Entscheid"]]
    names = [name for name in subset["Name"].unique() if pd.notna(name)]
    report = {}
    for name in names:
        person_data = subset[subset["Name"] == name]

        absences = person_data[person_data["Typ"] == "Absenz"]
        halfdays = person_data[person_data["Typ"] == "Halbtag"]
        delays = person_data[person_data["Typ"] == "Verspätung"]

        total_excused_absences = absences[absences["Entscheid"] == "entschuldigt"]["Dauer [L/min]"].sum() + halfdays["Dauer [L/min]"].sum()
        total_unexcused_absences = absences[absences["Entscheid"] == "unentschuldigt"]["Dauer [L/min]"].sum()
        total_unexcused_delays = delays[delays["Entscheid"] == "unentschuldigt"].shape[0]
        total_exam_absences = absences[absences["Typ"] == "Absenz"][absences["Datum bis"].isna()][absences["Proben"].notna()].shape[0]

        report[name] = {
            "Absenzen entsch.": total_excused_absences,
            "Absenzen unentsch.": total_unexcused_absences,
            "Verspätungen unentsch.": total_unexcused_delays,
            "1-Tages-Absenzen bei Proben": total_exam_absences
        }
    
    return report


def write_report(report, classbook_file, report_sheet):
    report_data = pd.DataFrame.from_dict(report, orient='index')
    report_data.index.name = 'Name'
    report_data.reset_index(inplace=True)

    with pd.ExcelWriter(classbook_file, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        report_data.to_excel(
            writer,
            sheet_name=report_sheet,
            startrow=1,
            startcol=1,
            index=False
    )


classbook_file, absences_sheet, report_sheet = load_env()
sheet = load_absences_sheet(classbook_file, absences_sheet)
report = analyze_absences(sheet)
write_report(report, classbook_file, report_sheet)