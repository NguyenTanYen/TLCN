from io import BytesIO

from openpyxl import Workbook


def test_department_excel_management_is_unavailable(client, admin):
    assert client.get("/api/import/template.xlsx?scope=departments", headers=admin).status_code == 422
    workbook = Workbook()
    file = BytesIO()
    workbook.save(file)
    response = client.post("/api/import/catalog?scope=departments&dry_run=false", headers=admin,
                           files={"file": ("departments.xlsx", file.getvalue())})
    assert response.status_code == 422
