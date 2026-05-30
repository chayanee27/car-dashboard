import streamlit as st
import pandas as pd
import datetime

# 1. ตั้งค่าหน้าตาเว็บเบื้องต้น
st.set_page_config(page_title="🚗 แดชบอร์ดตรวจสอบรถว่างรายวัน", layout="wide")
st.title("📋 ระบบตรวจสอบสถานะรถว่างและ พขร. (Real-time)")
st.subheader("ดึงข้อมูลโดยตรงจากไฟล์คิวงานหลักออนไลน์")

# 2. ฟังก์ชันโหลดข้อมูลจากไฟล์ Excel อัตโนมัติ (ใส่ระบบ Cache เพื่อไม่ให้เว็บช้า)
@st.cache_data(ttl=60) # ให้รีเฟรชข้อมูลใหม่จากไฟล์ Excel ทุกๆ 60 วินาที
def load_excel_data():
    # ⚠️ ให้แทนที่ลิงก์ด้านล่างนี้ด้วย URL ลิงก์ตรง (Direct Download Link) ของไฟล์ Excel ของคุณที่อยู่บน Cloud
    excel_url = "https://egatucc-my.sharepoint.com/:x:/g/personal/599658_egat_co_th/IQAxrHVHEFhZTpNxWxqeMvUyAVtpP_Y18p58yKlc8AilAtw?e=Jnb566"
    
    # อ่านชีท 'มี.ค.' และ 'รายชื่อพขร.' เข้ามาในระบบ Python
    df_march = pd.read_excel(excel_url, sheet_name="มี.ค.")
    df_drivers = pd.read_excel(excel_url, sheet_name="รายชื่อพขร.")
    return df_march, df_drivers

try:
    df_march, df_drivers = load_excel_data()
    
    # 3. ส่วนควบคุมบนหน้าเว็บ (Sidebar Filter)
    st.sidebar.header("🎯 เลือกเงื่อนไขการดูข้อมูล")
    
    # ตัวเลือกวันที่ (ดึงมาจากหัวคอลัมน์วันที่ในชีท มี.ค.)
    date_cols = [col for col in df_march.columns if isinstance(col, (datetime.datetime, datetime.date)) or '2026' in str(col)]
    date_options = [str(col).split()[0] for col in date_cols] # แปลงเป็นข้อความวันที่รูปแบบ YYYY-MM-DD
    
    selected_date_str = st.sidebar.selectbox("📅 เลือกวันที่ที่ต้องการตรวจสอบ:", date_options)
    
    # ค้นหาคอลัมน์จริงใน Excel ที่ตรงกับวันที่เลือก
    actual_date_col = [col for col in date_cols if str(col).split()[0] == selected_date_str][0]

    # 4. กลไกการประมวลผลรถว่าง (ทำหน้าที่เหมือนสูตร FILTER ใน Excel)
    # หารถคันที่ถูกคีย์ว่าเป็น TRUE (ติดงาน) ณ วันนั้น
    busy_cars = df_march[df_march[actual_date_col] == True]["เบอร์รถ"].tolist()
    
    # คัดกรองรายชื่อรถและ พขร. จากชีทรายชื่อพขร. ที่ไม่อยู่ในรายชื่อรถติดงาน (คือรถที่ว่าง)
    df_available = df_drivers[~df_drivers["เบอร์รถ"].isin(busy_cars)].copy()

    # 5. แยกประเภทรถเพื่อนำไปแสดงผลบน Dashboard การ์ดตัวเลข
    # (อ้างอิงเงื่อนไขเบอร์รถ: รถตู้ 1-77, สองประตู 94-97, หกล้อ 98)
    vans_avail = df_available[(df_available["เบอร์รถ"] >= 1) & (df_available["เบอร์รถ"] <= 77)]
    two_doors_avail = df_available[(df_available["เบอร์รถ"] >= 94) & (df_available["เบอร์รถ"] <= 97)]
    six_wheels_avail = df_available[df_available["เบอร์รถ"] == 98]

    # 6. แสดงผลยอดรวมด้านบนหน้าเว็บ (KPI Metrics)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🚐 รถตู้ที่ว่าง", f"{len(vans_avail)} คัน")
    col2.metric("🛻 รถ 2 ประตูที่ว่าง", f"{len(two_doors_avail)} คัน")
    col3.metric("🚛 รถ 6 ล้อที่ว่าง", f"{len(six_wheels_avail)} คัน")
    col4.metric("✨ รวมรถว่างทั้งหมด", f"{len(df_available)} คัน", delta_color="off")

    st.markdown("---")

    # 7. แสดงผลตารางรายชื่อรถและ พขร. ที่ว่างแบบละเอียด
    st.write(f"### 🔍 รายชื่อรถและ พขร. ที่พร้อมสแตนบาย ณ วันที่ {selected_date_str}")
    
    # ปรับแต่งหน้าตาตารางก่อนแสดงผล
    df_display = df_available[["เบอร์รถ", "ทะเบียนรถ / เลขข้าง"]].reset_index(drop=True)
    df_display.columns = ["เบอร์รถยนต์", "รายละเอียดป้ายทะเบียนรถ / รายชื่อ พขร."]
    
    # แสดงตารางบนหน้าเว็บ (ผู้ใช้สามารถกดค้นหาพิมพ์ชื่อ พขร. ในตารางนี้สดๆ ได้เลย)
    st.dataframe(df_display, use_container_width=True, height=500)

except Exception as e:
    st.error(f"❌ ไม่สามารถเชื่อมต่อข้อมูลได้ กรุณาตรวจสอบลิงก์ไฟล์ Excel หรือโครงสร้างชีทข้อมูล (ข้อผิดพลาด: {e})")
