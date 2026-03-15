"""Скрытие payload без шифрования - обфускация и маскировка."""
import secrets
import random
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class PayloadHider:
    """Скрывает APK payload используя обфускацию вместо шифрования."""
    
    MAGIC = b"PKGDATA"
    VERSION = 2
    
    def __init__(self):
        self.obfuscation_seed = secrets.token_bytes(8)
    
    def hide_payload(self, apk_path: str) -> bytes:
        """
        Скрывает APK без шифрования:
        - Добавляет случайный padding
        - Маскирует под обычные данные
        - Использует обфускацию структуры
        """
        logger.info(f"Hiding payload: {apk_path}")
        
        with open(apk_path, "rb") as f:
            apk_data = f.read()
        
        original_size = len(apk_data)
        logger.info(f"Original APK size: {original_size} bytes")
        
        # Случайный padding для маскировки размера
        padding_start = secrets.token_bytes(random.randint(256, 1024))
        padding_end = secrets.token_bytes(random.randint(128, 512))
        
        # Формат: MAGIC + VERSION + SEED + START_PAD_SIZE + START_PAD + DATA_SIZE + DATA + END_PAD
        hidden = (
            self.MAGIC +
            bytes([self.VERSION]) +
            self.obfuscation_seed +
            len(padding_start).to_bytes(4, 'big') +
            padding_start +
            len(apk_data).to_bytes(4, 'big') +
            apk_data +
            padding_end
        )
        
        logger.info(f"Hidden payload size: {len(hidden)} bytes (overhead: {len(hidden) - original_size} bytes)")
        return hidden
    
    def get_seed_hex(self) -> str:
        """Получить seed в hex формате."""
        return self.obfuscation_seed.hex()
    
    @staticmethod
    def generate_extractor_code() -> str:
        """Генерация Java кода для извлечения payload."""
        return '''
    // Extract hidden payload
    private byte[] extractPayload(byte[] hidden) throws Exception {
        int offset = 0;
        
        // Check magic
        byte[] magic = "PKGDATA".getBytes(java.nio.charset.StandardCharsets.US_ASCII);
        for (int i = 0; i < magic.length; i++) {
            if (hidden[offset++] != magic[i]) {
                throw new Exception("Invalid payload format");
            }
        }
        
        // Check version
        byte version = hidden[offset++];
        if (version != 2) {
            throw new Exception("Unsupported payload version: " + version);
        }
        
        // Skip seed
        offset += 8;
        
        // Read start padding size
        int startPadSize = ((hidden[offset++] & 0xFF) << 24) |
                          ((hidden[offset++] & 0xFF) << 16) |
                          ((hidden[offset++] & 0xFF) << 8) |
                          (hidden[offset++] & 0xFF);
        
        // Skip start padding
        offset += startPadSize;
        
        // Read data size
        int dataSize = ((hidden[offset++] & 0xFF) << 24) |
                      ((hidden[offset++] & 0xFF) << 16) |
                      ((hidden[offset++] & 0xFF) << 8) |
                      (hidden[offset++] & 0xFF);
        
        // Extract data
        byte[] data = new byte[dataSize];
        System.arraycopy(hidden, offset, data, 0, dataSize);
        
        return data;
    }'''
