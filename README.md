<div align="center">

# 🌀 Chaotic Audio Steganography Tool

**Secure Audio Steganography using Vectorized LSB and Chaos-Based Encryption**

[![Python Version](https://img.shields.io/badge/Python-3.11+-blue.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Paper](https://img.shields.io/badge/DOI-10.64470%2Felene.2025.12-b31b1b.svg)](https://doi.org/10.64470/elene.2025.12)

[![PySide6](https://img.shields.io/badge/PySide6-6.9.1-41cd52?style=flat&logo=qt&logoColor=white)](https://www.pyside.org/)
[![NumPy](https://img.shields.io/badge/numpy-%23013243.svg?style=flat&logo=numpy&logoColor=white)](https://numpy.org/)
[![SciPy](https://img.shields.io/badge/SciPy-%230C55A5.svg?style=flat&logo=scipy&logoColor=white)](https://scipy.org/)
[![Pillow](https://img.shields.io/badge/Pillow-%2311557c.svg?style=flat&logo=python&logoColor=white)](https://python-pillow.org/)

</div>

## 📖 Overview

This repository provides the **official Python implementation** of the research presented in the article:
> **Secure Audio Steganography using Vectorized LSB and Chaos-Based Encryption** > *Zeynel Ümit Korkmaz*, *Fahrettin Horasan*, *Zeynep Çetinkaya* > *Electrical Engineering and Energy*, **Online First (2025)** > DOI: [10.64470/elene.2025.12](https://doi.org/10.64470/elene.2025.12)

The project implements a hybrid security framework that combines **7 different chaotic maps** with **Least Significant Bit (LSB)** steganography. Unlike traditional loop-based methods, this tool utilizes **NumPy-based vectorization** to ensure high computational efficiency for embedding image or text data into `.wav` audio files.

> 🧠 **Author’s Note** > The complete software implementation, GUI, and experimental results were developed by **Zeynel Ümit Korkmaz** as part of his undergraduate senior project at Kırıkkale University.  
> Co-authors contributed to manuscript preparation, translation, and academic supervision. 
> This repository represents the open-source release of the codebase used in the published paper.

<div align="center">
  <h3>📸 Application Preview</h3>
  <p>
    <img src="screenshots/encryption_step1.png" width="45%" alt="Step 1: Setup Encryption">
    &nbsp; &nbsp; <img src="screenshots/encryption_step2.png" width="45%" alt="Step 2: Generate Composite Key">
  </p>
  <p>
    <i>Left: <b>Setup Phase</b> - Entering the secret key and selecting the Chaotic Map (e.g., Chua Circuit).<br>
    Right: <b>Result Phase</b> - The system generates a unique <b>Composite Key</b> (required for decryption) and saves the Stego Audio.</i>
  </p>
</div>

## 🚀 Features

| Feature | Description |
| :--- | :--- |
| **🌀 7 Chaotic Maps** | Logistic, Lorenz, PWLCM, Tent, Hénon, Chua, and Chebyshev maps are implemented. |
| **⚡ Vectorized LSB** | Embedding is performed using **NumPy matrix operations**, avoiding slow Python loops. |
| **🔑 Dynamic Keys** | Chaotic parameters (e.g., $r$, $x_0$) are derived deterministically from the user's key. |
| **🛡️ Enhanced Security** | Includes **transient (warm-up) periods** to discard initial predictable states. |
| **🎧 High Fidelity** | Achieves high imperceptibility (**PSNR > 100 dB**) with minimal distortion. |
| **🖥️ Modern GUI** | A user-friendly desktop interface built with **PySide6 / Qt**. |


## 🧰 Installation

**Requirements**
- Python ≥ 3.11
- Packages listed in `requirements.txt` (NumPy, SciPy, Pillow, PySide6, etc.)

**Setup**

```bash
# 1. Clone the repository
git clone https://github.com/umitkrkmz/Chaotic_Audio_Steganography.git
cd Chaotic_Audio_Steganography

# 2. Create a virtual environment (Recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## 🖥️ Usage

To launch the graphical user interface:
```bash
python main.py
```

**🔐 Encryption & Embedding**
1.  **Select content:** Choose "Text" or "Image" and upload/enter your data.
2.  **Cover Audio:** Upload a `.wav` file.
3.  **Key & Algorithm:** Enter a secret key and choose one of the 7 chaotic maps.
4.  **Process:** Click Encryption and save the resulting stego-audio file.

> **⚠️ Important:** The system generates a **composite key** at the end of the process (displayed in the GUI). You **must save this key**. It contains vital information (algorithm type, payload size, dimensions) required for decryption.

**🔓 Extraction & Decryption**
1.  Switch to the **Decrypt** tab.
2.  **Stego Audio:** Upload the audio file containing hidden data.
3.  **Composite Key:** Paste the full key string generated during encryption.
4.  **Process:** Click **Decrypt** to recover and save the original file.

## 🧪 Test Data
Sample images (`Baboon`, `Cameraman`, `Pepper`) and SQAM audio files used in the publication are included under the `tests/` directory. These files allow researchers to reproduce the experiments reported in the paper, including metrics such as PSNR, SSIM, and BER.

## 🧾 Citation

If you use this code or findings in your research, please cite:

> **Korkmaz, Z. Ü., Horasan, F., & Çetinkaya, Z. (2025).** Secure Audio Steganography using Vectorized LSB and Chaos-Based Encryption. *Electrical Engineering and Energy*. Advance online publication. https://doi.org/10.64470/elene.2025.12

**BibTeX:**
```bibtex
@article{korkmaz2025secure,
  title={Secure Audio Steganography using Vectorized LSB and Chaos-Based Encryption},
  author={Korkmaz, Zeynel Ümit and Horasan, Fahrettin and Çetinkaya, Zeynep},
  journal={Electrical Engineering and Energy},
  year={2025},
  doi={10.64470/elene.2025.12},
  note={Online First}
}
```

## 📄 License

- **Code:** [MIT License](LICENSE) © 2025 Zeynel Ümit Korkmaz  
- **Article:** Published under Creative Commons Attribution 4.0 International (CC BY 4.0)  
  ([10.64470/elene.2025.12](https://doi.org/10.64470/elene.2025.12))
