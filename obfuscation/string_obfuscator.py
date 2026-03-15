"""Обфускация строк для защиты от статического анализа."""
import base64
import secrets
import random
from typing import Dict, List


class StringObfuscator:
    """Обфускатор строк с несколькими методами защиты."""
    
    def __init__(self, key: bytes = None):
        self.key = key or secrets.token_bytes(16)
        self.obfuscated_strings: Dict[str, str] = {}
    
    def obfuscate_xor(self, text: str) -> str:
        """XOR обфускация с Base64."""
        text_bytes = text.encode('utf-8')
        obfuscated = bytes([text_bytes[i] ^ self.key[i % len(self.key)] 
                           for i in range(len(text_bytes))])
        return base64.b64encode(obfuscated).decode('ascii')
    
    def obfuscate_split(self, text: str) -> List[str]:
        """Разделение строки на части для усложнения анализа."""
        if len(text) < 4:
            return [text]
        
        parts = []
        chunk_size = random.randint(2, max(3, len(text) // 3))
        for i in range(0, len(text), chunk_size):
            parts.append(text[i:i+chunk_size])
        return parts
    
    def get_key_hex(self) -> str:
        """Получить ключ в hex формате."""
        return self.key.hex()
    
    @staticmethod
    def generate_decoder_methods() -> str:
        """Генерация обфусцированных методов декодирования для Java."""
        # Используем короткие имена методов для усложнения анализа
        return '''
    // String decoder
    private static String d(String e, String k) {
        try {
            byte[] kb = h(k);
            byte[] eb = android.util.Base64.decode(e, android.util.Base64.DEFAULT);
            byte[] r = new byte[eb.length];
            for (int i = 0; i < eb.length; i++) {
                r[i] = (byte)(eb[i] ^ kb[i % kb.length]);
            }
            return new String(r, java.nio.charset.StandardCharsets.UTF_8);
        } catch (Exception ex) {
            return "";
        }
    }
    
    // Hex to bytes
    private static byte[] h(String s) {
        int l = s.length();
        byte[] d = new byte[l / 2];
        for (int i = 0; i < l; i += 2) {
            d[i / 2] = (byte)((Character.digit(s.charAt(i), 16) << 4)
                             + Character.digit(s.charAt(i + 1), 16));
        }
        return d;
    }
    
    // String concatenation helper
    private static String c(String... parts) {
        StringBuilder sb = new StringBuilder();
        for (String p : parts) {
            sb.append(p);
        }
        return sb.toString();
    }'''
