import pandas as pd
import numpy as np
import os
import glob
from sklearn.impute import KNNImputer
from scipy.interpolate import splrep, splev

def process_weather_data(input_dir, output_dir):
    print("=== BẮT ĐẦU XỬ LÝ VÀ VÁ LỖI DỮ LIỆU THỜI TIẾT ===")
    os.makedirs(output_dir, exist_ok=True)
    weather_files = glob.glob(os.path.join(input_dir, "*.csv"))
    
    # Bác sĩ 1: KNN (Dành cho lỗi cục bộ ngắn ngày)
    knn_imputer = KNNImputer(n_neighbors=5, weights='distance')
    
    for file_path in weather_files:
        filename = os.path.basename(file_path)
        print(f"\nĐang phân tích: {filename}...")
        
        df = pd.read_csv(file_path)
        
        # BƯỚC 3: ĐỒNG BỘ MÚI GIỜ
        if 'date' in df.columns:
            df.rename(columns={'date': 'Date'}, inplace=True)
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'], utc=True)
            # Đảm bảo dữ liệu được sắp xếp đúng theo thứ tự thời gian trước khi nội suy
            df = df.sort_values(by='Date').reset_index(drop=True)
            
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        missing_count = df[numeric_cols].isnull().sum().sum()
        
        if missing_count == 0:
            print("  -> Dữ liệu nguyên vẹn. Không cần vá lỗi.")
        else:
            print(f"  -> Phát hiện {missing_count} ô trống. Kích hoạt Hệ thống vá lỗi kép...")
            
            # Tách riêng các cột để xử lý
            for col in numeric_cols:
                # Tìm các đoạn bị khuyết liên tục
                is_nan = df[col].isnull()
                
                # BƯỚC 2: VÁ LỖI CHUỖI DÀI (B-Spline)
                # Dùng spline bậc 3 (cubic) để vẽ đường cong cho các mảng trống lớn
                # Pandas hỗ trợ gọi trực tiếp phương thức nội suy spline dưới nền scipy
                df[col] = df[col].interpolate(method='spline', order=3, limit_direction='both')
                
            # BƯỚC 1: VÁ LỖI CỤC BỘ (KNN)
            # Sau khi Spline đã lo các mảng lớn, nếu còn sót lại các giá trị trống ở rìa hoặc dị biệt
            # KNN sẽ quét qua lần cuối để đảm bảo sự hợp lý về mặt vật lý
            df_final = knn_imputer.fit_transform(df[numeric_cols])
            df[numeric_cols] = df_final
            print("  -> Đã vá xong bằng thuật toán B-Spline và KNN.")
        
        output_path = os.path.join(output_dir, filename)
        df.to_csv(output_path, index=False)
        print(f"  -> Đã lưu vào kho: {output_path}")

if __name__ == "__main__":
    INPUT_WEATHER = "data/raw/weather"
    OUTPUT_WEATHER = "data/processed/weather"
    
    # Cần cài đặt thêm thư viện scipy cho B-Spline:
    # pip install scipy scikit-learn
    
    process_weather_data(INPUT_WEATHER, OUTPUT_WEATHER)
    print("\n[HOÀN TẤT] XONG LUỒNG DỮ LIỆU THỜI TIẾT!")