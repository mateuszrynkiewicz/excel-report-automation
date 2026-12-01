import pytest

from excel_report.loader import NoInputFilesError, load_files, normalise_column


@pytest.mark.parametrize("raw,expected", [
    ("  Order Date ", "order_date"), ("Amount (PLN)", "amount_pln"), ("Sales-Rep", "sales_rep"),
])
def test_normalise_column(raw, expected):
    assert normalise_column(raw) == expected


def test_load_files_reads_excel_and_csv(input_dir):
    frames = load_files(input_dir)
    assert len(frames) == 2
    assert all("source_file" in f.columns and "date" in f.columns for f in frames)


def test_load_files_skips_broken_file(input_dir):
    (input_dir / "broken.xlsx").write_text("not really excel")
    assert len(load_files(input_dir)) == 2


def test_load_files_empty_folder(tmp_path):
    with pytest.raises(NoInputFilesError):
        load_files(tmp_path)


def test_load_files_missing_folder(tmp_path):
    with pytest.raises(NoInputFilesError):
        load_files(tmp_path / "nope")
