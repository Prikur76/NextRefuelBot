# Local Secrets Directory

Эта директория предназначена для хранения конфиденциальных файлов, которые не должны попадать в систему контроля версий.

## Файлы в этой директории:

### service_account.json
Файл учетных данных Google Service Account для работы с Google Sheets.

### Как получить service_account.json:

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте новый проект или выберите существующий
3. Включите Google Sheets API:
   - Перейдите в "APIs & Services" > "Library"
   - Найдите "Google Sheets API" и нажмите "Enable"
4. Создайте Service Account:
   - Перейдите в "APIs & Services" > "Credentials"
   - Нажмите "Create Credentials" > "Service Account"
   - Заполните данные и создайте аккаунт
5. Сгенерируйте ключ:
   - В списке Service Accounts нажмите на созданный аккаунт
   - Перейдите в вкладку "Keys"
   - Нажмите "Add Key" > "Create new key"
   - Выберите формат JSON
   - Скачанный файл сохраните как `service_account.json` в этой директории

6. Предоставьте доступ к таблице:
   - Откройте вашу Google таблицу
   - Нажмите "Share" и добавьте email из поля "client_email" файла service_account.json
   - Дайте права на редактирование

### Структура service_account.json:
```json
{
  "type": "service_account",
  "project_id": "your-project-id",
  "private_key_id": "...",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
  "client_email": "your-service-account@your-project-id.iam.gserviceaccount.com",
  "client_id": "...",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs"
}
