# Hệ thống quản lý giải đấu thể thao / esports (Tournament OOP)

Đồ án cuối kỳ môn **Phương pháp lập trình hướng đối tượng (Python) – HK1 2026–2027**.  
**Đề tài 3:** Quản lý giải đấu (thể thao/esports) 

## Thông tin thực hiện
- **Sinh viên:** Trần Tuấn Kiệt
- **MSSV:** 21120490
- **Repository:** https://github.com/Starpen1/quanlygiaidau
- **Tag Mốc 1:** `moc1`

## Yêu cầu môi trường
- Python 3.12 trở lên

## Cài đặt
Mở PowerShell tại thư mục gốc của dự án và chạy:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```
## Kiểm tra
```powershell
ruff check .
mypy --strict src
pytest
```

## Đã làm ở Mốc 1
- Người và đội: `Person`, `Member`, `Player`, `Coach`, `Team`, lưu/khôi phục qua dict
- Trận đấu: `MatchResult`, `Match`, lịch vòng tròn (`RoundRobinScheduler`)
- Tính điểm: bóng đá, cờ vua, esports
- Quỹ lương phạt tuyến tính và quy tắc Homegrown

## Dự kiến ở Mốc 2
- Swiss, knockout, nhiều giai đoạn
- Bảng xếp hạng, Elo, đọc CSV và xuất file
- (Tùy chọn) phạt lũy tiến, chuyển nhượng

## Nguồn tham khảo thuật toán
- Thuật toán xếp lịch vòng tròn sử dụng **Circle Method** (Round-robin tournament):  
  Arunachalam Y, *Tournament Scheduling*, NRICH (University of Cambridge): https://nrich.maths.org/articles/tournament-scheduling