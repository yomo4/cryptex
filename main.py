"""Главный модуль для запуска криптера."""
import logging
import sys
from pathlib import Path
from dotenv import load_dotenv

from core.apk_crypter import APKCrypter

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('crypter.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Основная функция."""
    if len(sys.argv) < 2:
        print("=" * 60)
        print("APK Crypter v2 - Обфускация и скрытие payload")
        print("=" * 60)
        print("\nИспользование:")
        print("  python main.py <path_to_apk>")
        print("\nПример:")
        print("  python main.py app.apk")
        print("  python main.py C:\\path\\to\\your\\app.apk")
        print("\nРезультат будет сохранен в папку 'output/'")
        print("=" * 60)
        sys.exit(1)
    
    apk_path = sys.argv[1]
    
    if not Path(apk_path).exists():
        logger.error(f"APK файл не найден: {apk_path}")
        sys.exit(1)
    
    logger.info("=" * 60)
    logger.info("APK Crypter v2 - Obfuscation Mode")
    logger.info("=" * 60)
    
    try:
        crypter = APKCrypter()
        output_apk = crypter.create_crypted_apk(apk_path)
        
        stats = crypter.get_stats()
        
        logger.info("=" * 60)
        logger.info("УСПЕШНО!")
        logger.info(f"Выходной APK: {output_apk}")
        logger.info(f"Режим: {stats['mode']}")
        logger.info(f"Ключ обфускации: {stats['obfuscation_key'][:16]}...")
        logger.info(f"Payload seed: {stats['payload_seed'][:16]}...")
        logger.info("=" * 60)
        
        print(f"\n✓ Обфусцированный APK создан: {output_apk}")
        
    except Exception as e:
        logger.error(f"Ошибка: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
