# Script tuần 12

Hash playbook lấy bằng `sha256sum` trên MON01. Độ dài vault lấy bằng `stat -c %s` trên `/home/bong/.ansible/.vault_pass`, kết quả 33 byte. SSH AZURE01 kiểm tra TCP `20.243.24.91:22` từ MON01, lần đo tối 16/12 là UP. pip-audit chạy `python -m pip_audit -r requirements.txt`.
