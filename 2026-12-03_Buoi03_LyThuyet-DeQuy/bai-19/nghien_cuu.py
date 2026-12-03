"""Nghiên cứu mở rộng: Đọc cây danh mục chi tiêu tháng 7 từ chuỗi JSON bằng module json,
chuyển đệ quy sang dạng tuple (tên, list) và in báo cáo bằng category_report.
"""
import json
from danh_muc import category_report

JULY_JSON = """
{
  "name": "Tháng 7",
  "items": [
    {
      "name": "Ăn uống",
      "items": [
        150000,
        {
          "name": "Trà sữa & Cà phê",
          "items": [55000, 40000, -15000]
        },
        95000
      ]
    },
    {
      "name": "Di chuyển",
      "items": [
        {"name": "Xăng", "items": [120000]},
        {"name": "Gửi xe", "items": [10000, 10000]}
      ]
    },
    {
      "name": "Học tập",
      "items": [280000]
    },
    {
      "name": "Du lịch",
      "items": []
    }
  ]
}
"""


def json_to_category(node):
    """Chuyển đệ quy dict JSON {"name": ..., "items": [...]} sang tuple (tên, list)."""
    name = node["name"]
    converted_items = []
    for item in node["items"]:
        if isinstance(item, dict):
            converted_items.append(json_to_category(item))
        else:
            converted_items.append(item)
    return (name, converted_items)


if __name__ == "__main__":
    raw_data = json.loads(JULY_JSON)
    july_category = json_to_category(raw_data)
    print("=== BÁO CÁO CHI TIÊU THÁNG 7 (TỪ JSON) ===")
    print(category_report(july_category))
