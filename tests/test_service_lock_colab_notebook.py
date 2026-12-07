import json
from pathlib import Path


def test_service_lock_colab_notebook_python_cells_compile():
    notebook_path = (
        Path(__file__).resolve().parents[1]
        / "notebooks/colab/HeartTwin_Service_Lock_Refresh.ipynb"
    )
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))

    assert notebook["nbformat"] == 4
    cells = notebook.get("cells")
    assert isinstance(cells, list) and cells

    code_cells = [cell for cell in cells if cell.get("cell_type") == "code"]
    assert code_cells

    for number, cell in enumerate(code_cells, 1):
        source = "".join(cell.get("source", []))
        compile(source, f"hearttwin_colab_cell_{number}", "exec")
