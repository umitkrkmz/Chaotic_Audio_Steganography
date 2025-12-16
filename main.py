import sys
from pathlib import Path
import numpy as np
import scipy.io.wavfile as wav
import math
import matplotlib.pyplot as plt
from PIL import Image

from Chaotic_Algorithms.Logistic_Map import Logistic_Map
from Chaotic_Algorithms.Lorenz_System import Lorenz_Attractor
from Chaotic_Algorithms.Tent_Map import Tent_Map
from Chaotic_Algorithms.PWLCM import PWLCM
from Chaotic_Algorithms.Henon_Map import Henon_Map
from Chaotic_Algorithms.Chua_Circuit import Chua_Circuit
from Chaotic_Algorithms.Chebyshev_Map import Chebyshev_Map

from EncryptionType import EncryptionType , ContentType , ImageType , ImageColor

from PySide6.QtWidgets import QApplication, QMainWindow, QFileDialog
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt

from ui_form import Ui_MainWindow

class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        # set the window size
        self.setFixedSize(593, 435)
        
        # --------------- set algorithm combobox ---------------
        chaotic_algorithms = [
            "Chebyshev Map", 
            "Chua Circuit", 
            "Henon Map", 
            "Logistic Map", 
            "Lorenz Attractor" , 
            "PWLCM", 
            "Tent Map"]
        
        self.ui.cmb_algorithms.addItems(chaotic_algorithms)
        
        self.ui.cmb_algorithms.setItemData(5, "Piecewise Linear Chaotic Map", role=Qt.ItemDataRole.ToolTipRole)  
        self.ui.cmb_algorithms.setItemData(7, "A Three-Dimensional No-Equilibrium Chaotic System", role=Qt.ItemDataRole.ToolTipRole)
        
        # encryption variables
        self.encryption_key = ""
        
        # new key
        self.new_key = ""
        
        # file path and data
        self.audio_path = ""
        self.audio_data = ""
        self.text_path = ""
        self.text_data = ""
        self.image_path = ""
        
        self.cover_audio_path = ""
        
        
        # Content type
        self.content_type = ""
        
        
        # set invisible
        self.ui.grp_box_save_sound_file.setVisible(False)
        
        
        # --------------- butons and signals -----------------
        # upload text file and save text file tab widget
        self.ui.btn_upload_file.clicked.connect(self.uploaded_txt)
        self.ui.btn_upload_sound.clicked.connect(self.uploaded_audio)
        self.ui.btn_upload_image.clicked.connect(self.uploaded_image)
        self.ui.btn_txt_save.clicked.connect(self.save_text)
    
        # encryption tab widget
        self.ui.btn_save_key.clicked.connect(self.save_key)
        self.ui.btn_encryption.clicked.connect(self.encrypt_and_hiding)
        self.ui.btn_save_sound_file.clicked.connect(self.save_audio_file)
        
        # decrypt tab widget
        self.ui.btn_decrypt.clicked.connect(self.decrypt_process)
        self.ui.btn_upload_cover_sound.clicked.connect(self.uploaded_cover_audio)
    
        # upload tab widget radio buttons and set visible
        self.ui.radio_btn_upload_img.toggled.connect(self.toggle_select)
        self.ui.radio_btn_upload_text_file.toggled.connect(self.toggle_select)
        self.ui.radio_btn_write_text.toggled.connect(self.toggle_select)
        
        self.ui.radio_btn_write_text.setChecked(True)
        
        self.ui.grp_box_upload_image.setVisible(False)
        self.ui.grp_box_upload_txt_file.setVisible(False)
        self.ui.grp_box_write_text.setVisible(True)
        

    # ----------------- Upload tab widget toggle selects -----------------
    def toggle_select(self):
        if self.ui.radio_btn_write_text.isChecked() == True:
            self.ui.grp_box_write_text.setVisible(True)
            self.ui.grp_box_upload_image.setVisible(False)
            self.ui.grp_box_upload_txt_file.setVisible(False)
        elif self.ui.radio_btn_upload_text_file.isChecked() == True:
            self.ui.grp_box_write_text.setVisible(False)
            self.ui.grp_box_upload_image.setVisible(False)
            self.ui.grp_box_upload_txt_file.setVisible(True)
        elif self.ui.radio_btn_upload_img.isChecked() == True:
            self.ui.grp_box_write_text.setVisible(False)
            self.ui.grp_box_upload_image.setVisible(True)
            self.ui.grp_box_upload_txt_file.setVisible(False)
        
    #region ------------- Choose Data ------------- 
    # ----------------- Upload image -----------------
    def uploaded_image(self):
        self.image_path, _ = QFileDialog.getOpenFileName(self, "Open Image File", "", "Image Files (*.jpg *.jpeg *.png)")
        self.ui.lbl_upload_file_message_img.setText(f"Selected File: {Path(self.image_path).name}")
        self.content_type = ContentType.image.value 
    
    # ----------------- Text Read or Write -----------------
    def uploaded_txt(self):
        self.text_path, _ = QFileDialog.getOpenFileName(self, "Open Text File", "", "Text Files (*.txt)")
        
        text_file_name = Path(self.text_path).name
        
        with open(self.text_path, "r") as file:
            self.text_data = file.read()
        
        self.ui.lbl_upload_file_message.setText(f"Selected File: {text_file_name}")
        self.content_type = ContentType.text.value
        
    def save_text(self):
        self.text_data = self.ui.txt_massege_input.toPlainText()
        self.ui.lbl_upload_file_message.setText(f"Text Saved")
        self.content_type = ContentType.text.value
    
    # ----------------- Upload Sound -----------------
    def uploaded_audio(self):
        self.audio_path, _ = QFileDialog.getOpenFileName(self, "Select Wav File", "", "Wav File (*.wav)")
        self.ui.lbl_upload_file_message_sound.setText(f"Selected File: {Path(self.audio_path).name}")
    
    def uploaded_cover_audio(self):
        self.cover_audio_path, _ = QFileDialog.getOpenFileName(self, "Select Wav File", "", "Wav File (*.wav)")
        self.ui.lbl_upload_file_message_sound_2.setText(f"Selected File: {Path(self.cover_audio_path).name}")
    #endregion
    
    # ----------------- Save Key -----------------
    def save_key(self):
        if self.ui.text_key.text() == "":
            self.ui.lbl_status_info.setText("Please enter a key")
            return
        
        self.encryption_key = self.ui.text_key.text()
        self.ui.lbl_status_info.setText("Key Saved")
        
    
    # ----------------- Read Sound -----------------
    def read_audio(self):
        self.audio_sample_rate, self.audio_data = wav.read(self.audio_path)
        self._audio_shape = self.audio_data.shape
        self._audio_dtype = self.audio_data.dtype
    
    def cover_read_audio(self):
        self.audio_sample_rate, self.audio_data = wav.read(self.cover_audio_path)
        self._audio_shape = self.audio_data.shape
        self._audio_dtype = self.audio_data.dtype
        
        
    # ----------------- Encryption process -----------------
    def return_key(self):
        sum_key_ascii = 0
        
        if (len(self.encryption_key) <10):
            sum_key_ascii = sum([ord(i) for i in self.encryption_key])
        else:
            sum_key_ascii = sum([ord(i) for i in self.encryption_key[:10]])
        
        
        if sum_key_ascii > 4000:
            sum_key_ascii = 4000
        
        return sum_key_ascii
    
    
    # ----------------- Generate Message Bit Indexs -----------------
    def generate_message_bit_indexs(self, length_message_bit: int, n: int, shuffle: bool = False):
        # sequential embedding
        total = n * n
        if length_message_bit > total:
            self.ui.lbl_status_info.setText("Please select a longer audio file!")
            return None
        # plain indices: 0..k-1
        return np.arange(length_message_bit, dtype=np.int64)
    
        
    # ----------------- XOR Encryption -----------------
    def xor_encryption(self, data_bytes: bytes):
        idx = self.ui.cmb_algorithms.currentIndex()
        
        # Key generation and chaotic map preparation
        self.new_key = sum_key_ascii = self.return_key()
        
        # Encrypt according to the selected algorithm
        if idx == 0: # Chebyshev
            chebyshev = Chebyshev_Map(length=len(data_bytes))
            chebyshev.set_params_from_key(sum_key_ascii)
            keys = chebyshev.generate_sequence()
            return chebyshev.encrypt(keys, data_bytes)
            
        elif idx == 1: # Chua
            chua = Chua_Circuit()
            chua.set_params_from_key(sum_key_ascii) 
            keys = chua.generate_keys_chua_xyz(len(data_bytes))
            return chua.encrypt(keys, data_bytes)
            
        elif idx == 2: # Henon
            henon = Henon_Map(n=len(data_bytes))
            henon.set_params_from_key(sum_key_ascii) 
            keys = henon.generate_henon_sequence()
            return henon.encrypt(keys, data_bytes)
            
        elif idx == 3: # Logistic
            logistic = Logistic_Map(iteration=len(data_bytes))
            logistic.set_params_from_key(sum_key_ascii) 
            x_values = logistic.execute()
            normalized_x_values = logistic.mapping_Key(x_values)
            return logistic.encrypt(normalized_x_values, data_bytes)
            
        elif idx == 4: # Lorenz
            lorenz = Lorenz_Attractor(iteration=len(data_bytes))
            lorenz.set_params_from_key(sum_key_ascii)
            xyzs = lorenz.execute()
            key_values = lorenz.mapping_key(xyzs)
            return lorenz.encrypt(key_values, data_bytes)
            
        elif idx == 5: # PWLCM
            pwlcm = PWLCM(n=len(data_bytes))
            pwlcm.set_params_from_key(sum_key_ascii) 
            key_values = pwlcm.generate_sequence()
            key_values = pwlcm.normalize_sequence(key_values)
            return pwlcm.encrypt(key_values, data_bytes)
            
        elif idx == 6: # Tent
            tent = Tent_Map(n=len(data_bytes))
            tent.set_params_from_key(sum_key_ascii) 
            key_values = tent.execute()
            key_values = tent.mapping_key(key_values)
            return tent.encrypt(key_values, data_bytes)

        self.ui.lbl_status_info.setText("Please select an encryption algorithm")
        return b"" # Return null byte

    
    
    # ----------------- Square Matrix Operations -----------------
    def to_square_matrix(self):
        flat_array = self.audio_data.flatten()
        length = len(flat_array)
        n = math.ceil(math.sqrt(length))
        new_length = n * n
        new_array = np.zeros(new_length, dtype=np.int16)
        new_array[:length] = flat_array
        matrix = new_array.reshape((n, n))
        return matrix, length, n
    
    def from_square_matrix(self,matrix, original_length):
        flat = matrix.ravel()[:original_length]
        if hasattr(self, "_audio_shape"):
            return flat.reshape(self._audio_shape)
        original_shape = (original_length // 2, 2)
        return flat.reshape(original_shape)
    
    
    
    def encrypt_text(self):
        if not self.text_data:
            self.ui.lbl_status_info.setText("Please enter a text or upload a text file")
            return

        # 1. Convert text to UTF-8 bytes
        data_bytes = self.text_data.encode("utf-8")

        # 2. Encrypt the byte array
        enc_bytes = self.xor_encryption(data_bytes)
        if not enc_bytes:
            self.ui.lbl_status_info.setText("Encryption failed (XOR returned empty)")
            return # Encryption failed

        self.read_audio()
        square_matrix, original_length, n = self.to_square_matrix()

        # 3. Use Bytes
        bits = np.unpackbits(np.frombuffer(enc_bytes, dtype=np.uint8))
        len_bits = int(bits.size)

        
        flat_idx = self.generate_message_bit_indexs(len_bits, n, False)
        if flat_idx is None:
            self.ui.lbl_status_info.setText("Encryption failed: Data is too large for the audio file.")
            return

        # LSB
        flat = square_matrix.reshape(-1)
        sel  = flat[flat_idx].astype(np.int16)
        flat[flat_idx] = (sel & np.int16(~1)) | bits[:flat_idx.size].astype(np.int16)


        recovered_audio_data = self.from_square_matrix(square_matrix, original_length)
        self.audio_data = recovered_audio_data.astype(self.audio_data.dtype)

        
        self.ui.grp_box_save_sound_file.setVisible(True)

        tmp = self.new_key
        idx = self.ui.cmb_algorithms.currentIndex()

        algos = [
            EncryptionType.Chebyshev, EncryptionType.Chua, EncryptionType.Henon,
            EncryptionType.logistic,  EncryptionType.lorenz, EncryptionType.PWLCM,
            EncryptionType.Tent_map  
        ]
        algo_val = algos[idx].value if 0 <= idx < len(algos) else EncryptionType.Chebyshev.value

        
        self.new_key = (
            f"{tmp}%{algo_val}%{len_bits}%{self.content_type}%"
            f"{ImageType.not_supported.value}@{ImageColor.not_supported.value}@{0}@{0}"
        )

        self.ui.text_key.setText(self.new_key)
        self.ui.lbl_status_info.setText("New key generated")

    
    
    def encrypt_image(self):
        if not self.image_path:
            self.ui.lbl_status_info.setText("Please select an image file")
            return

        image = Image.open(self.image_path)
        if image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        img_mode = image.mode
        image_x_size, image_y_size = image.size

        # Color and format
        fmt_map = {"PNG": ImageType.PNG.value, "JPEG": ImageType.JPEG.value}
        img_format_value = fmt_map.get(image.format, ImageType.PNG.value)
        img_color_value = ImageColor.RGB.value if img_mode == "RGB" else ImageColor.L.value

        # 1. Convert image to raw bytes
        arr = np.asarray(image, dtype=np.uint8)
        data_bytes = arr.tobytes() 

        # 2. Encrypt byte array
        enc_bytes = self.xor_encryption(data_bytes) 
        
        if not enc_bytes:
            self.ui.lbl_status_info.setText("Encryption failed (XOR returned empty)")
            return

        # read sound and convert square matrix
        self.read_audio()
        square_matrix, original_length, n = self.to_square_matrix()

        
        bits = np.unpackbits(np.frombuffer(enc_bytes, dtype=np.uint8))
        len_bits = int(bits.size)

        
        flat_idx = self.generate_message_bit_indexs(len_bits, n, False)
        if flat_idx is None:
            self.ui.lbl_status_info.setText("Encryption failed: Data is too large for the audio file.")
            return

        
        flat = square_matrix.reshape(-1)
        sel  = flat[flat_idx].astype(np.int16)
        flat[flat_idx] = (sel & np.int16(~1)) | bits[:flat_idx.size].astype(np.int16)

        
        recovered = self.from_square_matrix(square_matrix, original_length)
        self.audio_data = recovered.astype(self.audio_data.dtype)

        
        self.ui.grp_box_save_sound_file.setVisible(True)
        tmp = self.new_key 
        idx = self.ui.cmb_algorithms.currentIndex()
        algos = [
            EncryptionType.Chebyshev, EncryptionType.Chua, EncryptionType.Henon,
            EncryptionType.logistic,  EncryptionType.lorenz, EncryptionType.PWLCM,
            EncryptionType.Tent_map
        ]
        algo_val = algos[idx].value if 0 <= idx < len(algos) else EncryptionType.Chebyshev.value
        self.new_key = (
            f"{tmp}%{algo_val}%{len_bits}%{self.content_type}%"
            f"{img_format_value}@{img_color_value}@{image_x_size}@{image_y_size}"
        )
        self.ui.text_key.setText(self.new_key)
        self.ui.lbl_status_info.setText("New key generated")

             
 
    def encrypt_and_hiding(self):
        self.ui.grp_box_save_sound_file.setVisible(False)
        self.ui.text_new_sound_name.setText("")


        if self.ui.radio_btn_write_text.isChecked() == True or self.ui.radio_btn_upload_text_file.isChecked() == True:
            self.image_path = ""
            self.encrypt_text()
            
        elif self.ui.radio_btn_upload_img.isChecked() == True :
            self.text_data = ""
            self.encrypt_image()
        
       
    # ----------------- Save Sound File -----------------
    def save_audio_file(self):
        file_name = self.ui.text_new_sound_name.text().strip() + ".wav"
        save, _ = QFileDialog.getSaveFileName(self, "Save", file_name, "WAV (*.wav)")
        
        if save:
            wav.write(save, self.audio_sample_rate, self.audio_data)
            self.ui.lbl_status_info.setText("Audio file saved")
        else:
            self.ui.lbl_status_info.setText("File not saved")
    
        
    # ----------------------------------------------------- Decrypt Process -----------------------------------------------------    
    def decrypt_image(self, sum_ascii, encryption_type, len_text_binary, img_info):
        # img_info: "{img_format_value}@{img_color_value}@{x}@{y}"
        img_type, img_color, img_x_size, img_y_size = img_info.split("@")
        img_x_size = int(img_x_size)
        img_y_size = int(img_y_size)
        len_bits = int(len_text_binary)

        
        self.cover_read_audio()
        square_matrix, original_length, n = self.to_square_matrix()

        
        flat_idx = self.generate_message_bit_indexs(len_bits, n, False)
        if flat_idx is None:
            self.ui.lbl_decrypt_info.setText("Analysis failed")
            return

        
        flat = square_matrix.reshape(-1)
        bit_arr = (flat[flat_idx] & 1).astype(np.uint8)

        
        # Extract the raw encrypted bytes from the LSB
        expected_len_bytes = (len_bits + 7) // 8
        enc_bytes = np.packbits(bit_arr)[:expected_len_bytes].tobytes()
        
       
        # Pass the raw encrypted bytes to the xor_decryption function
        img_bytes = self.xor_decryption(int(sum_ascii), enc_bytes, encryption_type)

        
        if img_color == ImageColor.RGB.value:
            expected = img_x_size * img_y_size * 3
            if len(img_bytes) < expected:
                self.ui.lbl_decrypt_info.setText("Analysis failed: image payload is shorter than expected.")
                return
            arr = np.frombuffer(img_bytes[:expected], dtype=np.uint8).reshape((img_y_size, img_x_size, 3))
        elif img_color == ImageColor.L.value:
            expected = img_x_size * img_y_size
            if len(img_bytes) < expected:
                self.ui.lbl_decrypt_info.setText("Analysis failed: image payload is shorter than expected.")
                return
            arr = np.frombuffer(img_bytes[:expected], dtype=np.uint8).reshape((img_y_size, img_x_size))
        else:
            self.ui.lbl_decrypt_info.setText("Unsupported image color mode in key.")
            return

        new_image = Image.fromarray(arr)

        
        save, _ = QFileDialog.getSaveFileName(self, "Save", "new_image.png", "PNG (*.png);;JPEG (*.jpeg)")
        if save:
            new_image.save(save)
            self.ui.lbl_decrypt_info.setText("Image saved")
        else:
            self.ui.lbl_decrypt_info.setText("Image not saved")

        
          
    def decrypt_text(self, sum_ascii, encryption_type, len_text_binary):
        self.cover_read_audio()
        square_matrix, original_length, n = self.to_square_matrix()


        len_bits = int(len_text_binary)
        flat_idx = self.generate_message_bit_indexs(len_bits, n, False)
        if flat_idx is None:
            self.ui.lbl_decrypt_info.setText("Analysis failed")
            return


        flat = square_matrix.reshape(-1)
        bit_arr = (flat[flat_idx] & 1).astype(np.uint8)


        # Extract the raw encrypted bytes from the LSB
        expected_len_bytes = (len_bits + 7) // 8
        enc_bytes = np.packbits(bit_arr)[:expected_len_bytes].tobytes()

        # Pass the raw encrypted bytes to the xor_decryption function
        dec_bytes = self.xor_decryption(int(sum_ascii), enc_bytes, encryption_type)


        save, _ = QFileDialog.getSaveFileName(self, "Save", "new_text.txt", "text files (*.txt)")
        if save:
            try:
                # Convert to string only when writing to file (after decoding)
                with open(save, "w", encoding="utf-8") as f:
                    f.write(dec_bytes.decode("utf-8"))
                self.ui.lbl_decrypt_info.setText("File saved")
            except Exception as e:
                self.ui.lbl_decrypt_info.setText(f"File save error (maybe UTF-8 decode failed): {e}")
        else:
            self.ui.lbl_decrypt_info.setText("File not saved")

        
    

    # ----------------- XOR Decryption -----------------
    def xor_decryption(self, sum_ascii: int, enc_bytes: bytes, encryption_type: str) -> bytes:
        """
        Takes encrypted byte array (enc_bytes) and returns decrypted byte array.
        """
        
        # Get the required key length from the length of the encrypted bytes
        length = len(enc_bytes)
        
        # Decrypt according to the selected algorithm
        if encryption_type == EncryptionType.Chebyshev.value:
            chebyshev = Chebyshev_Map(length=length)
            chebyshev.set_params_from_key(sum_ascii)
            keys = chebyshev.generate_sequence()
            return chebyshev.decrypt(keys, enc_bytes)
            
        elif encryption_type == EncryptionType.Chua.value:
            chua = Chua_Circuit()
            chua.set_params_from_key(sum_ascii) 
            keys = chua.generate_keys_chua_xyz(length)
            return chua.decrypt(keys, enc_bytes)
            
        elif encryption_type == EncryptionType.Henon.value:
            henon = Henon_Map(n=length)
            henon.set_params_from_key(sum_ascii) 
            keys = henon.generate_henon_sequence()
            return henon.decrypt(keys, enc_bytes)
            
        elif encryption_type == EncryptionType.logistic.value:
            logistic = Logistic_Map(iteration=length)
            logistic.set_params_from_key(sum_ascii) 
            x_values = logistic.execute()
            normalized_x_values = logistic.mapping_Key(x_values)
            return logistic.decrypt(normalized_x_values, enc_bytes)
            
        elif encryption_type == EncryptionType.lorenz.value:
            lorenz = Lorenz_Attractor(iteration=length)
            lorenz.set_params_from_key(sum_ascii)
            xyzs = lorenz.execute()
            key_values = lorenz.mapping_key(xyzs)
            return lorenz.decrypt(key_values, enc_bytes)
            
        elif encryption_type == EncryptionType.PWLCM.value:
            pwlcm = PWLCM(n=length)
            pwlcm.set_params_from_key(sum_ascii) 
            key_values = pwlcm.generate_sequence()
            key_values = pwlcm.normalize_sequence(key_values)
            return pwlcm.decrypt(key_values, enc_bytes)
            
        elif encryption_type == EncryptionType.Tent_map.value:
            tent = Tent_Map(n=length)
            tent.set_params_from_key(sum_ascii) 
            key_values = tent.execute()
            key_values = tent.mapping_key(key_values)
            return tent.decrypt(key_values, enc_bytes)
        
        self.ui.lbl_status_info.setText("Unknown encryption type in key")
        return b"" # Return null byte if unsuccessful

    
      
    def decrypt_process(self):        
        if self.ui.text_key_enter.text() == "" and self.cover_audio_path == "":
            self.ui.lbl_decrypt_info.setText("Please enter a key and select a sound file")
            return
        elif self.ui.text_key_enter.text() == "" and self.cover_audio_path != "":
            self.ui.lbl_decrypt_info.setText("Please enter a key")
            return
        elif self.ui.text_key_enter.text() != "" and self.cover_audio_path == "":
            self.ui.lbl_decrypt_info.setText("Please select a sound file")
            return


        # key information
        key = self.ui.text_key_enter.text()
        sum_ascii, encryption_type, len_text_binary, content_type, img_info = key.split("%")
        
        if content_type == ContentType.image.value:
            self.decrypt_image(sum_ascii, encryption_type, len_text_binary,img_info)
        elif content_type == ContentType.text.value:
            self.decrypt_text(sum_ascii, encryption_type, len_text_binary)
        
      
# -------------------------------------- Main --------------------------------------

def apply_qss(app: QApplication, mode: str = "system"):
    if mode == "system":
        scheme = app.styleHints().colorScheme()  # Qt.ColorScheme
        is_dark = (scheme == Qt.ColorScheme.Dark)
    else:
        is_dark = (mode.lower() == "dark")

    qss_path = Path("qss/minimal_dark.qss" if is_dark else "qss/minimal_light.qss")
    app.setStyleSheet(qss_path.read_text(encoding="utf-8"))



def main():
    plt.ioff()
    
    app = QApplication(sys.argv)
    
    # Apply according to system contact
    apply_qss(app, "system")
    
    app.styleHints().colorSchemeChanged.connect(lambda _: apply_qss(app, "system"))
    
    widget = MainWindow()
    widget.setWindowTitle("Chaotic Audio Steganography (CAS)")
    widget.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
