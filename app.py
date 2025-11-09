import streamlit as st
import numpy as np
from PIL import Image, ImageOps
import random
import io

# --- Fungsi Bantuan ---

def pil_to_download_button(pil_img, filename, button_text):
    """Membuat tombol download untuk gambar PIL."""
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    return st.download_button(
        label=button_text,
        data=buf.getvalue(),
        file_name=filename,
        mime="image/png"
    )

# --- Implementasi Bagian A: Skema (2,2) Biner --- 

def encrypt_binary_2_2(img):
    """
    Mengenkripsi gambar biner menggunakan skema (2,2).
    
    """
    img_binary = img.convert('1', dither=Image.Dither.NONE)
    width, height = img_binary.size
    share1_data = np.zeros((height * 2, width * 2), dtype='uint8')
    share2_data = np.zeros((height * 2, width * 2), dtype='uint8')
    
    pattern_A = np.array([[255, 0], [0, 255]], dtype='uint8')
    pattern_B = np.array([[0, 255], [255, 0]], dtype='uint8')
    
    for y in range(height):
        for x in range(width):
            pixel = img_binary.getpixel((x, y))
            h_idx, w_idx = y * 2, x * 2
            
            if pixel == 0:  # Piksel PUTIH
                if random.random() > 0.5:
                    share1_data[h_idx:h_idx+2, w_idx:w_idx+2] = pattern_A
                    share2_data[h_idx:h_idx+2, w_idx:w_idx+2] = pattern_A
                else:
                    share1_data[h_idx:h_idx+2, w_idx:w_idx+2] = pattern_B
                    share2_data[h_idx:h_idx+2, w_idx:w_idx+2] = pattern_B
            else:  # Piksel HITAM (pixel == 255)
                if random.random() > 0.5:
                    share1_data[h_idx:h_idx+2, w_idx:w_idx+2] = pattern_A
                    share2_data[h_idx:h_idx+2, w_idx:w_idx+2] = pattern_B
                else:
                    share1_data[h_idx:h_idx+2, w_idx:w_idx+2] = pattern_B
                    share2_data[h_idx:h_idx+2, w_idx:w_idx+2] = pattern_A
                    
    img_share1 = Image.fromarray(share1_data, 'L')
    img_share2 = Image.fromarray(share2_data, 'L')
    
    return img_share1, img_share2

def decrypt_binary_2_2(img1, img2):
    """
    Melakukan dekripsi dengan menumpuk (stacking) shares. 
    """
    data1 = np.array(img1.convert('1'))
    data2 = np.array(img2.convert('1'))
    stacked_data = np.logical_or(data1, data2)
    stacked_img = Image.fromarray(stacked_data.astype('uint8') * 255, 'L')
    return stacked_img

# --- Implementasi Bagian B: Skema XOR Warna --- 

def encrypt_color_xor(img):
    """
    Mengenkripsi gambar berwarna menggunakan metode XOR. 
    """
    img_data = np.array(img.convert('RGB'))
    shape = img_data.shape
    share1_data = np.random.randint(0, 256, size=shape, dtype='uint8')
    share2_data = np.bitwise_xor(img_data, share1_data)
    img_share1 = Image.fromarray(share1_data, 'RGB')
    img_share2 = Image.fromarray(share2_data, 'RGB')
    return img_share1, img_share2

def decrypt_color_xor(img1, img2):
    """
    Melakukan dekripsi dengan XOR kedua share. 
    """
    img1_data = np.array(img1.convert('RGB'))
    img2_data = np.array(img2.convert('RGB'))
    result_data = np.bitwise_xor(img1_data, img2_data)
    img_result = Image.fromarray(result_data, 'RGB')
    return img_result

# --- Fungsi Clear State (BARU) ---
def clear_state_A():
    """Membersihkan session state untuk Enkripsi A."""
    st.session_state.enc_share1_A = None
    st.session_state.enc_share2_A = None

def clear_state_B():
    """Membersihkan session state untuk Enkripsi B."""
    st.session_state.enc_share1_B = None
    st.session_state.enc_share2_B = None
    
def clear_state_D():
    """Membersihkan session state untuk Dekripsi."""
    st.session_state.dec_result = None

# --- Struktur GUI Streamlit ---

st.set_page_config(page_title="Proyek Kriptografi Visual", layout="wide")
st.title("Proyek Implementasi Kriptografi Visual")

# Inisialisasi Session State (BARU)
if 'enc_share1_A' not in st.session_state: st.session_state.enc_share1_A = None
if 'enc_share2_A' not in st.session_state: st.session_state.enc_share2_A = None
if 'enc_share1_B' not in st.session_state: st.session_state.enc_share1_B = None
if 'enc_share2_B' not in st.session_state: st.session_state.enc_share2_B = None
if 'dec_result' not in st.session_state: st.session_state.dec_result = None


tab1, tab2, tab3 = st.tabs([
    "Enkripsi Biner (Bagian A)", 
    "Enkripsi Warna (Bagian B)",
    "Dekripsi (Gabungkan Share)"
])

# --- TAB 1: Enkripsi Biner (A) ---
with tab1:
    st.header("Bagian A: Enkripsi (2,2) Biner")
    st.info("Upload gambar biner untuk dipecah menjadi 2 share .")
    
    uploaded_file_A = st.file_uploader(
        "Upload citra BINER (PNG, JPG, BMP)", 
        type=["png", "jpg", "bmp"], 
        key="A",
        on_change=clear_state_A
    )

    if uploaded_file_A:
        original_image_A = Image.open(uploaded_file_A)
        st.image(original_image_A.convert('L'), caption="Gambar Asli", width=300)

        if st.button("Proses Enkripsi (2,2)", key="btn_A"):
            with st.spinner("Membuat shares..."):
                st.session_state.enc_share1_A, st.session_state.enc_share2_A = encrypt_binary_2_2(original_image_A)
            st.success("Enkripsi Biner selesai! Silakan download kedua share.")

    # Tampilkan hasil JIKA ada di session state
    if st.session_state.enc_share1_A is not None:
        st.subheader("Hasil Enkripsi (Shares)")
        col1, col2 = st.columns(2)
        with col1:
            st.image(st.session_state.enc_share1_A, caption="Share 1 ")
            pil_to_download_button(st.session_state.enc_share1_A, "share1_A.png", "Download Share 1")
        with col2:
            st.image(st.session_state.enc_share2_A, caption="Share 2 ")
            pil_to_download_button(st.session_state.enc_share2_A, "share2_A.png", "Download Share 2")

# --- TAB 2: Enkripsi Warna (B) ---
with tab2:
    st.header("Bagian B: Enkripsi (XOR) Warna")
    st.info("Implementasi Pilihan 2: Metode XOR .")

    uploaded_file_B = st.file_uploader(
        "Upload citra WARNA (PNG, JPG, BMP)", 
        type=["png", "jpg", "bmp"], 
        key="B",
        on_change=clear_state_B
    )
    
    if uploaded_file_B:
        original_image_B = Image.open(uploaded_file_B).convert('RGB')
        st.image(original_image_B, caption="Gambar Asli", width=300)

        if st.button("Proses Enkripsi (XOR)", key="btn_B"):
            with st.spinner("Membuat shares..."):
                st.session_state.enc_share1_B, st.session_state.enc_share2_B = encrypt_color_xor(original_image_B)
            st.success("Enkripsi XOR selesai! Silakan download kedua share.")

    # Tampilkan hasil JIKA ada di session state
    if st.session_state.enc_share1_B is not None:
        st.subheader("Hasil Enkripsi (Shares)")
        col1, col2 = st.columns(2)
        with col1:
            st.image(st.session_state.enc_share1_B, caption="Share 1 (Acak)")
            pil_to_download_button(st.session_state.enc_share1_B, "share1_B.png", "Download Share 1")
        with col2:
            st.image(st.session_state.enc_share2_B, caption="Share 2 (Acak)")
            pil_to_download_button(st.session_state.enc_share2_B, "share2_B.png", "Download Share 2")

# --- TAB 3: Dekripsi (Gabungkan) (BARU) ---
with tab3:
    st.header("Dekripsi: Gabungkan Shares")
    st.info("Upload 2 file share yang telah Anda download untuk digabungkan kembali.")
    
    share1_file = st.file_uploader("Upload Share 1", type=["png"], key="D1", on_change=clear_state_D)
    share2_file = st.file_uploader("Upload Share 2", type=["png"], key="D2", on_change=clear_state_D)
    
    metode = st.radio(
        "Pilih Metode Dekripsi:", 
        ["Tumpuk (Stacking) - Untuk Biner/Bagian A", "XOR - Untuk Warna/Bagian B"], 
        key="metode_D", 
        on_change=clear_state_D
    )
    
    if share1_file and share2_file:
        if st.button("Gabungkan Shares!", key="btn_D"):
            img1 = Image.open(share1_file)
            img2 = Image.open(share2_file)
            
            with st.spinner("Menggabungkan shares..."):
                if "Tumpuk" in metode:
                    st.session_state.dec_result = decrypt_binary_2_2(img1, img2)
                else: # "XOR"
                    st.session_state.dec_result = decrypt_color_xor(img1, img2)
            st.success("Proses penggabungan selesai!")

    # Tampilkan hasil dekripsi JIKA ada
    if st.session_state.dec_result is not None:
        st.subheader("Hasil Penggabungan (Dekripsi)")
        st.image(st.session_state.dec_result, caption="Hasil Gabungan ")
        pil_to_download_button(st.session_state.dec_result, "result.png", "Download Result")