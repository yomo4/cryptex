# 🚀 Быстрый старт

## Локальный запуск (Windows)

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Настройка для Telegram бота

```bash
# Скопируйте файл примера
copy .env.example .env

# Откройте .env в блокноте и добавьте токен бота
notepad .env
```

В файле `.env` замените:
```
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

На ваш реальный токен от [@BotFather](https://t.me/BotFather)

### 3. Запуск

**Обфускация одного APK:**
```bash
python main.py path\to\your\app.apk
```

**Запуск Telegram бота:**
```bash
python telegram_bot.py
```

---

## Развертывание на VDS (Ubuntu/Debian)

### Быстрая установка (скопируйте и выполните)

```bash
# 1. Обновление системы
apt update && apt upgrade -y

# 2. Установка зависимостей
apt install python3 python3-pip python3-venv openjdk-11-jdk wget unzip git -y

# 3. Установка Android SDK
mkdir -p /opt/android-sdk && cd /opt/android-sdk
wget https://dl.google.com/android/repository/commandlinetools-linux-9477386_latest.zip
unzip commandlinetools-linux-9477386_latest.zip && rm commandlinetools-linux-9477386_latest.zip
mkdir -p cmdline-tools/latest
mv cmdline-tools/* cmdline-tools/latest/ 2>/dev/null || true

# 4. Настройка переменных окружения
export ANDROID_HOME=/opt/android-sdk
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin

# 5. Установка Android компонентов
yes | sdkmanager --licenses
sdkmanager "platform-tools" "platforms;android-34" "build-tools;34.0.0"

# 6. Добавление в bashrc
cat >> ~/.bashrc << 'EOF'
export ANDROID_HOME=/opt/android-sdk
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/build-tools/34.0.0
EOF
source ~/.bashrc

# 7. Установка проекта
mkdir -p /opt/apk-crypter && cd /opt/apk-crypter
# Загрузите файлы проекта сюда (через git, scp или ftp)

# 8. Установка Python зависимостей
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 9. Настройка .env
cat > .env << 'EOF'
TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN_HERE
ANDROID_HOME=/opt/android-sdk
JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
EOF
chmod 600 .env

# 10. Создание systemd сервиса
cat > /etc/systemd/system/apk-crypter-bot.service << 'EOF'
[Unit]
Description=APK Crypter Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/apk-crypter
EnvironmentFile=/opt/apk-crypter/.env
ExecStart=/opt/apk-crypter/venv/bin/python telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 11. Запуск сервиса
systemctl daemon-reload
systemctl enable apk-crypter-bot
systemctl start apk-crypter-bot

# 12. Проверка статуса
systemctl status apk-crypter-bot
```

### Управление ботом на VDS

```bash
# Просмотр логов в реальном времени
journalctl -u apk-crypter-bot -f

# Перезапуск бота
systemctl restart apk-crypter-bot

# Остановка бота
systemctl stop apk-crypter-bot

# Статус бота
systemctl status apk-crypter-bot
```

### Автоочистка временных файлов

```bash
cat > /etc/cron.daily/clean-apk-temp << 'EOF'
#!/bin/bash
find /opt/apk-crypter/temp/ -type f -mtime +1 -delete
find /opt/apk-crypter/output/ -type f -mtime +1 -delete
EOF
chmod +x /etc/cron.daily/clean-apk-temp
```

---

## 📝 Получение токена Telegram бота

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot`
3. Введите имя бота (например: "My APK Crypter")
4. Введите username бота (например: "my_apk_crypter_bot")
5. Скопируйте токен (формат: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)
6. Добавьте токен в `.env` файл

---

## ✅ Проверка работы

### Локально (Windows)

```bash
# Тест обфускации
python main.py test.apk

# Запуск бота
python telegram_bot.py
```

### На VDS

```bash
# Проверка статуса
systemctl status apk-crypter-bot

# Проверка логов
journalctl -u apk-crypter-bot -n 50

# Тест обфускации
cd /opt/apk-crypter
source venv/bin/activate
python main.py test.apk
```

---

## 🆘 Частые проблемы

### "TELEGRAM_BOT_TOKEN не найден"
- Проверьте, что файл `.env` существует
- Убедитесь, что токен добавлен без пробелов
- Формат: `TELEGRAM_BOT_TOKEN=1234567890:ABC...`

### "Android SDK not found"
- Установите переменную `ANDROID_HOME`
- Windows: `set ANDROID_HOME=C:\Users\YourUser\AppData\Local\Android\Sdk`
- Linux: `export ANDROID_HOME=/opt/android-sdk`

### "Java not found"
- Установите JDK 11+
- Windows: Скачайте с [oracle.com](https://www.oracle.com/java/technologies/downloads/)
- Linux: `apt install openjdk-11-jdk`

### Бот не отвечает на VDS
```bash
# Проверьте статус
systemctl status apk-crypter-bot

# Посмотрите ошибки
journalctl -u apk-crypter-bot -n 100

# Перезапустите
systemctl restart apk-crypter-bot
```

---

## 📞 Поддержка

Если возникли проблемы:
1. Проверьте логи: `bot.log` или `crypter.log`
2. Убедитесь, что все зависимости установлены
3. Проверьте переменные окружения (ANDROID_HOME, JAVA_HOME)
