# APK Crypter v2 - Обфускация и скрытие payload

## 🔐 Описание

Криптер APK с фокусом на обфускацию вместо шифрования:

### Основные возможности

✅ **Скрытие payload без шифрования** - Payload прячется в лоадере с маскировкой  
✅ **Обфускация строк в DEX** - Строки не лежат открыто в DEX файле  
✅ **Сохранение метаданных** - Имя, иконка, package name из оригинала  
✅ **Динамическая подгрузка** - Payload извлекается во время выполнения  
✅ **Telegram бот** - Готовая интеграция для VDS сервера  

## 📁 Структура проекта

```
Acrypt/
├── core/
│   ├── apk_crypter.py          # Основной криптер
│   └── payload_hider.py        # Скрытие payload
├── obfuscation/
│   └── string_obfuscator.py    # Обфускация строк
├── builder/
│   └── stub_builder.py         # Сборка stub APK
├── templates/
│   └── loader_template.py      # Шаблон лоадера
├── main.py                     # Запуск криптера
├── telegram_bot.py             # Telegram бот
├── .env.example                # Пример конфигурации
└── README.md                   # Эта документация
```

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
# Установка Python пакетов
pip install -r requirements.txt
```

### 2. Настройка Android SDK

Убедитесь, что установлены:
- Android SDK (ANDROID_HOME)
- Java JDK 8+ (JAVA_HOME)
- Build Tools (aapt, d8, apksigner, zipalign)

### 3. Использование криптера

```bash
# Обфускация APK файла
python main.py your_app.apk

# Результат будет в папке output/
```

### 4. Настройка Telegram бота

```bash
# 1. Скопируйте пример конфигурации
copy .env.example .env

# 2. Отредактируйте .env и добавьте токен бота
# TELEGRAM_BOT_TOKEN=your_bot_token_here

# 3. Запустите бота
python telegram_bot.py
```

## 📝 Получение токена Telegram бота

1. Откройте Telegram и найдите [@BotFather](https://t.me/BotFather)
2. Отправьте команду `/newbot`
3. Следуйте инструкциям (имя бота, username)
4. Скопируйте полученный токен
5. Добавьте токен в файл `.env`:
   ```
   TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   ```

## 🖥️ Развертывание на VDS сервере

### Требования к серверу

- OS: Ubuntu 20.04+ / Debian 11+
- RAM: 2 GB минимум, 4 GB рекомендуется
- Disk: 10 GB свободного места
- CPU: 2 ядра минимум

### Установка на VDS

#### 1. Подключение к серверу

```bash
ssh root@your-server-ip
```

#### 2. Обновление системы

```bash
apt update && apt upgrade -y
```

#### 3. Установка Python и Java

```bash
# Python
apt install python3 python3-pip python3-venv -y

# Java
apt install openjdk-11-jdk -y

# Дополнительные пакеты
apt install wget unzip git -y
```

#### 4. Установка Android SDK

```bash
# Создаем директорию
mkdir -p /opt/android-sdk
cd /opt/android-sdk

# Скачиваем command line tools
wget https://dl.google.com/android/repository/commandlinetools-linux-9477386_latest.zip
unzip commandlinetools-linux-9477386_latest.zip
rm commandlinetools-linux-9477386_latest.zip

# Создаем структуру
mkdir -p cmdline-tools/latest
mv cmdline-tools/* cmdline-tools/latest/ 2>/dev/null || true

# Устанавливаем компоненты
export ANDROID_HOME=/opt/android-sdk
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin

yes | sdkmanager --licenses
sdkmanager "platform-tools" "platforms;android-34" "build-tools;34.0.0"
```

#### 5. Настройка переменных окружения

```bash
# Добавляем в ~/.bashrc
cat >> ~/.bashrc << 'EOF'
export ANDROID_HOME=/opt/android-sdk
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin
export PATH=$PATH:$ANDROID_HOME/platform-tools
export PATH=$PATH:$ANDROID_HOME/build-tools/34.0.0
EOF

# Применяем изменения
source ~/.bashrc
```

#### 6. Установка проекта

```bash
# Создаем директорию
mkdir -p /opt/apk-crypter
cd /opt/apk-crypter

# Загружаем проект (через git или scp)
git clone your-repo-url .
# или
# scp -r /local/path/* root@server:/opt/apk-crypter/

# Создаем виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Устанавливаем зависимости
pip install -r requirements.txt
```

#### 7. Настройка .env файла

```bash
# Создаем .env файл
cat > .env << 'EOF'
TELEGRAM_BOT_TOKEN=your_bot_token_here
ANDROID_HOME=/opt/android-sdk
JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
EOF

# Защищаем файл
chmod 600 .env
```

#### 8. Создание systemd сервиса

```bash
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

# Перезагружаем systemd
systemctl daemon-reload

# Запускаем сервис
systemctl start apk-crypter-bot

# Включаем автозапуск
systemctl enable apk-crypter-bot

# Проверяем статус
systemctl status apk-crypter-bot
```

### Управление сервисом

```bash
# Просмотр логов
journalctl -u apk-crypter-bot -f

# Перезапуск
systemctl restart apk-crypter-bot

# Остановка
systemctl stop apk-crypter-bot

# Статус
systemctl status apk-crypter-bot
```

### Автоматическая очистка временных файлов

```bash
# Создаем cron задачу
cat > /etc/cron.daily/clean-apk-temp << 'EOF'
#!/bin/bash
find /opt/apk-crypter/temp/ -type f -mtime +1 -delete
find /opt/apk-crypter/output/ -type f -mtime +1 -delete
EOF

chmod +x /etc/cron.daily/clean-apk-temp
```

## 🔧 Как это работает

### 1. Скрытие payload

```
Формат: [MAGIC][VERSION][SEED][PAD_SIZE][PADDING][DATA_SIZE][APK_DATA][END_PAD]
```

- Добавляется случайный padding для маскировки
- Payload не шифруется, только обфусцируется

### 2. Обфускация строк

```java
// Вместо открытого текста:
String filename = "payload.bin";

// Генерируется обфусцированный код:
String filename = d("YWJjZGVmZ2g=", "a1b2c3d4e5f6");
```

### 3. Динамическая подгрузка

1. Лоадер читает скрытый payload из assets
2. Извлекает оригинальный APK
3. Сохраняет во временную директорию
4. Устанавливает через PackageInstaller
5. Запускает установленное приложение

## 📊 Команды Telegram бота

- `/start` или `/help` - Справка
- `/stats` - Статистика бота
- Отправьте APK файл - Обфускация

## 🛠️ Troubleshooting

### Бот не отвечает

```bash
# Проверяем статус
systemctl status apk-crypter-bot

# Смотрим логи
journalctl -u apk-crypter-bot -n 100

# Проверяем токен
cat /opt/apk-crypter/.env
```

### Ошибки Android SDK

```bash
# Проверяем переменные
echo $ANDROID_HOME
echo $JAVA_HOME

# Проверяем инструменты
which aapt
which d8
which apksigner
```

### Нехватка памяти

```bash
# Добавляем swap
fallocate -l 2G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

## 📄 Лицензия

Для образовательных целей.

## 👨‍💻 Автор

APK Crypter v2 - 2026
