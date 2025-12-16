from enum import Enum


class EncryptionType(Enum):
    logistic = "000"
    lorenz = "001"
    Tent_map = "002"
    PWLCM = "003"
    Henon = "004"
    Chua = "005"
    Chebyshev = "006"


class ContentType(Enum):
    image = "000"
    text = "001"
    
class ImageType(Enum):
    PNG = "000"
    JPEG = "001"
    not_supported = "002"

class ImageColor(Enum):
    RGB = "000"
    L = "001"
    not_supported = "002"
    
    