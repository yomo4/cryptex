"""Telegram бот для обфускации APK файлов."""
import os
import logging
from pathlib import Path
import telebot
from dotenv import load_dotenv

from core.apk_crypter import APKCrypter

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Токен бота из .env файла
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN не найден в .env файле!")
    logger.error("Создайте файл .env и добавьте: TELEGRAM_BOT_TOKEN=your_token_here")
    exit(1)

# Создаем бота
bot = telebot.TeleBot(BOT_TOKEN)

# Временная директория для файлов
TEMP_DIR = Path("temp/telegram")
TEMP_DIR.mkdir(parents=True, exist_ok=True)


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    """Приветственное сообщение."""
    welcome_text = """
🔐 APK Crypter Bot v2

Этот бот обфусцирует ваши APK файлы.

📋 Возможности:
• Скрытие payload без шифрования
• Обфускация строк в DEX
• Сохранение всех метаданных (имя, иконка)
• Динамическая подгрузка

📤 Как использовать:
1. Отправьте APK файл боту
2. Дождитесь обработки (1-3 минуты)
3. Получите обфусцированный APK

⚠️ Ограничения:
• Максимальный размер файла: 50 МБ
• Обработка может занять время

Отправьте APK файл для начала работы.
"""
    bot.reply_to(message, welcome_text)


@bot.message_handler(commands=['stats'])
def send_stats(message):
    """Статистика бота."""
    stats_text = f"""
📊 Статистика бота

🤖 Статус: Работает
📁 Временная папка: {TEMP_DIR}
💾 Место на диске: {get_disk_space()}

Версия: 2.0.0
Режим: Обфускация без шифрования
"""
    bot.reply_to(message, stats_text)


def get_disk_space():
    """Получить информацию о свободном месте."""
    try:
        import shutil
        total, used, free = shutil.disk_usage("/")
        free_gb = free // (2**30)
        return f"{free_gb} GB свободно"
    except:
        return "Недоступно"


@bot.message_handler(content_types=['document'])
def handle_document(message):
    """Обработка загруженного документа."""
    try:
        document = message.document
        
        # Проверяем, что это APK файл
        if not document.file_name.endswith('.apk'):
            bot.reply_to(
                message,
                "❌ Пожалуйста, отправьте APK файл.\n"
                "Файл должен иметь расширение .apk"
            )
            return
        
        # Проверяем размер файла (макс 50 МБ)
        max_size = 50 * 1024 * 1024  # 50 MB
        if document.file_size > max_size:
            bot.reply_to(
                message,
                f"❌ Файл слишком большой.\n"
                f"Максимальный размер: {max_size // (1024*1024)} МБ\n"
                f"Размер вашего файла: {document.file_size // (1024*1024)} МБ"
            )
            return
        
        # Отправляем сообщение о начале обработки
        status_msg = bot.reply_to(
            message,
            f"⏳ Обработка файла: {document.file_name}\n"
            f"Размер: {document.file_size // 1024} КБ\n\n"
            "Пожалуйста, подождите..."
        )
        
        # Скачиваем файл
        logger.info(f"Downloading APK: {document.file_name} from user {message.from_user.id}")
        file_info = bot.get_file(document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # Сохраняем входной APK
        input_apk = TEMP_DIR / f"input_{message.chat.id}_{document.file_name}"
        with open(input_apk, 'wb') as f:
            f.write(downloaded_file)
        
        logger.info(f"APK saved: {input_apk}")
        
        # Обновляем статус
        bot.edit_message_text(
            f"⚙️ Обфускация APK...\n"
            f"Файл: {document.file_name}\n\n"
            "Это может занять 1-3 минуты...",
            message.chat.id,
            status_msg.message_id
        )
        
        # Обфусцируем APK
        logger.info(f"Starting obfuscation for: {input_apk}")
        crypter = APKCrypter()
        output_apk = crypter.create_crypted_apk(str(input_apk))
        
        stats = crypter.get_stats()
        logger.info(f"Obfuscation complete: {output_apk}")
        
        # Обновляем статус
        bot.edit_message_text(
            f"📤 Отправка обфусцированного APK...\n"
            f"Файл: {Path(output_apk).name}",
            message.chat.id,
            status_msg.message_id
        )
        
        # Отправляем обфусцированный APK
        with open(output_apk, 'rb') as f:
            bot.send_document(
                message.chat.id,
                f,
                caption=(
                    f"✅ Обфускация завершена!\n\n"
                    f"📁 Оригинал: {document.file_name}\n"
                    f"📁 Результат: {Path(output_apk).name}\n"
                    f"🔐 Режим: {stats['mode']}\n\n"
                    f"⚠️ Установите APK на устройство для проверки."
                )
            )
        
        # Удаляем статусное сообщение
        bot.delete_message(message.chat.id, status_msg.message_id)
        
        # Очищаем временные файлы
        try:
            input_apk.unlink()
            Path(output_apk).unlink()
            logger.info("Temporary files cleaned")
        except Exception as e:
            logger.warning(f"Failed to clean temp files: {e}")
        
    except Exception as e:
        logger.error(f"Error processing APK: {e}", exc_info=True)
        bot.reply_to(
            message,
            f"❌ Ошибка при обработке APK:\n{str(e)}\n\n"
            "Пожалуйста, попробуйте еще раз или обратитесь к администратору."
        )


@bot.message_handler(func=lambda message: True)
def handle_other(message):
    """Обработка других сообщений."""
    bot.reply_to(
        message,
        "📤 Пожалуйста, отправьте APK файл для обфускации.\n\n"
        "Используйте /help для получения справки."
    )


def main():
    """Запуск бота."""
    logger.info("=" * 60)
    logger.info("APK Crypter Telegram Bot v2")
    logger.info("=" * 60)
    logger.info("Bot started. Waiting for messages...")
    
    try:
        bot.infinity_polling()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot error: {e}", exc_info=True)


if __name__ == "__main__":
    main()
