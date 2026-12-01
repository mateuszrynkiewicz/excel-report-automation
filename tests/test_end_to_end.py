import openpyxl

from excel_report.cli import main


def test_cli_builds_formatted_workbook(input_dir, tmp_path):
    out = tmp_path / "report.xlsx"
    code = main(["--input", str(input_dir), "--output", str(out), "--log-file", str(tmp_path / "r.log")])
    assert code == 0 and out.exists()

    wb = openpyxl.load_workbook(out)
    assert wb.sheetnames[0] == "Summary"
    assert {"Data", "By product", "Monthly pivot"} <= set(wb.sheetnames)
    assert len(wb["Summary"]._charts) == 1

    data = wb["Data"]
    assert data.max_row == 1 + 4                 # 5 input rows - 1 duplicate
    assert data.auto_filter.ref and data.freeze_panes == "A2"
    assert data["A1"].font.bold


def test_cli_returns_2_when_no_input(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    assert main(["--input", str(empty), "--output", str(tmp_path / "x.xlsx"),
                 "--log-file", str(tmp_path / "r.log")]) == 2
