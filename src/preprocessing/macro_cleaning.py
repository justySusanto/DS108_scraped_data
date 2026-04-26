import pandas as pd
import os

def process_macro_data(input_file, output_file):
    print("=== BẮT ĐẦU XỬ LÝ DỮ LIỆU VĨ MÔ (CPI) ===")
    
    # 1. Đọc dữ liệu lạm phát thô
    print(f"Đang đọc: {input_file}...")
    df = pd.read_csv(input_file)
    print(f"  -> Dữ liệu ban đầu: {len(df)} dòng (chỉ có dữ liệu đầu mỗi tháng)")
    
    # 2. ĐỒNG BỘ MÚI GIỜ (BƯỚC 3)
    df['Date'] = pd.to_datetime(df['Date'], utc=True)
    
    # 3. MỞ RỘNG TRỤC THỜI GIAN VÀ FORWARD-FILL (BƯỚC 4)
    # Lấy ngày bắt đầu và ngày kết thúc của toàn bộ tập dữ liệu
    start_date = df['Date'].min()
    end_date = df['Date'].max()
    
    # Tạo một "khung xương" thời gian liên tục TỪNG NGÀY MỘT (Daily frequency)
    # 'D' nghĩa là Daily. Khung xương này có độ dài ~1800 ngày.
    daily_index = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Ép cái khung xương mới này vào bảng dữ liệu hiện tại
    # Lệnh này sẽ tạo ra hàng loạt ngày mới bị trống dữ liệu (NaN)
    df.set_index('Date', inplace=True)
    df = df.reindex(daily_index)
    
    # Kéo giãn dữ liệu từ trên xuống dưới lấp đầy các ô NaN (Forward Fill)
    df['US_CPI'] = df['US_CPI'].ffill()
    
    # Đưa cột Date trở về trạng thái bình thường
    df.reset_index(inplace=True)
    df.rename(columns={'index': 'Date'}, inplace=True)
    
    print(f"  -> Đã thực hiện Forward-fill. Dữ liệu nở ra thành: {len(df)} dòng (liên tục từng ngày)")
    
    # 4. Lưu thành phẩm
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False)
    print(f"  -> Đã lưu dữ liệu vĩ mô làm sạch tại: {output_file}")

if __name__ == "__main__":
    # Đường dẫn file
    INPUT_MACRO = "data/raw/macro/us_inflation.csv"
    OUTPUT_MACRO = "data/processed/macro/us_inflation.csv"
    
    process_macro_data(INPUT_MACRO, OUTPUT_MACRO)