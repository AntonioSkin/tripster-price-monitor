#!/usr/bin/env python3
"""
Мониторинг цен экскурсий на Tripster.
Проверяет цены и отправляет уведомление в Telegram при изменении.
Для использования в GitHub Actions.
"""

import requests
import json
import os
import base64
from datetime import datetime
import time # Добавляем импорт time для задержек

# Конфигурация из переменных окружения
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
GITHUB_REPO = os.getenv('GITHUB_REPO')

# Список экскурсий для мониторинга
EXCURSIONS = [
    {"id": 51192, "title": "Всё включено: магия Чёрного и Чарынского каньонов, экзотика озёр Кольсай и Каинды"},
    {"id": 57434, "title": "Природа Казахстана: 5 лучших мест за 1 день из Алматы"},
    {"id": 96862, "title": "Комфорт-маршрут по озёрам Каинды, Кольсай и Чарынскому каньону"},
    {"id": 51584, "title": "Озёра Каинды и Кольсай, Черный и Чарынский каньоны — все сокровища Алматы"},
    {"id": 85543, "title": "Топ-локации Казахстана: степи, скалы и горные озёра. Поездка из Алматы"},
    {"id": 83542, "title": "1 день красоты: каньоны Чарын и Чёрный, озёра Кольсай и Каинды"},
    {"id": 102873, "title": "В Чарынский каньон через Тигровые горы — из Алматы"},
    {"id": 62177, "title": "Из Алматы в Алтын-Эмель: горы Катутау, Актау и Поющий бархан"},
    {"id": 58617, "title": "Плато Ассы, озеро Иссык, страусиная ферма, водопад: комфорт-маршрут, джипы, мини-группа"},
    {"id": 53900, "title": "Чарынский и Лунный каньоны + озеро Кольсай: групповое фотопутешествие по окрестностям Алматы"},
    {"id": 58568, "title": "Комфорт-маршрут на внедорожнике: озёра Каинды, Кольсай, Чарынский и Чёрный каньоны"},
    {"id": 70193, "title": "Комфорт-маршрут на внедорожнике: плато Ассы, озеро Иссык и водопад"},
    {"id": 51600, "title": "Каньоны востока: приключение на внедорожнике"},
    {"id": 53155, "title": "Иссыкское озеро и Медвежий водопад"},
    {"id": 54971, "title": "Прогулка по Чарынскому и Чёрному каньонам и озеру Каинды в компании фотографа-гида"},
    {"id": 55575, "title": "Фотопрогулка по озеру Кольсай и Чарынскому каньону (в небольшой группе)"},
    {"id": 54209, "title": "Обсерватория на плато Ассы и озеро Иссык — джип-путешествие из Алматы"},
    {"id": 52987, "title": "Город кочевников, Тамгалы-Тас и Поющий бархан — за 1 день"},
    {"id": 75208, "title": "По следам древнего океана Тетис"},
    {"id": 117523, "title": "Три чуда Алматинской области: Чарын, Иссык и Медвежий водопад"},
    {"id": 120781, "title": "Чарынский каньон и озеро Кольсай с комфортом — из Алматы (всё включено)"},
    {"id": 117366, "title": "Кольсай, Каинды и каньоны Чарына — из Алматы"},
    {"id": 118832, "title": "Чарынский каньон и озеро Кольсай — из Алматы"},
    {"id": 109950, "title": "Из Алматы — к неземному Чарынскому каньону"},
    {"id": 59591, "title": "Из Алматы — на горное озеро Иссык!"},
    {"id": 30319, "title": "Чарынский каньон из Алматы"},
    {"id": 122651, "title": "Затерянный мир Казахстана: водопад Текес, озеро Тузколь и каньон Темирлик"},
    {"id": 127581, "title": "Чарынский каньон и озеро Кольсай с комфортом — индивидуальная экскурсия из Алматы"},
    {"id": 109984, "title": "На джипе к берегам реки Или — из Алматы"},
    {"id": 107412, "title": "Трансфер в горы: аэропорт Алматы — Медео"},
    {"id": 128352, "title": "Как в кино: фотосессия с лошадьми на фоне гор Алматы"},
    {"id": 107490, "title": "Трансфер Алматы — Хоргос и обратно за 1 день"},
    {"id": 130393, "title": "Из Алматы — в Заилийский Алатау"},
    {"id":135603,"title":"Выше облаков: Большое Алматинское озеро, Медео и Шымбулак"},
    {"id":130498,"title":"Алматы и Заилийский Алатау — за день увидеть всё самое красивое"},
    {"id":137697,"title":"Из Алматы на другую планету: Чарын, Бартогай и дикий Лунный каньон"},
    {"id":133922,"title":"В гости к кочевникам: день в этноауле с мастер-классами и обрядами"},
    {"id":137139,"title":"Чарынский каньон, Бестобе и Кольсайские озёра — из Алматы"},
    {"id":133633,"title":"Из Алматы в Алтын-Эмель: горы Катутау, Актау и Поющий бархан (в мини-группе)"},
    {"id":132086,"title":"Три жемчужины Алматы: Большое Алматинское озеро, Шымбулак и Медеу"},
    {"id":136921,"title":"Фотопутешествие из Алматы — к Поющему бархану и трём камням Ошактас"},
    {"id":54102,"title":"Алматы и горы за один день: от городских улочек до вершин Чимбулака"},
    {"id":136925,"title":"Из Алматы — в нацпарк «Алтын-Эмель»: горы Актау, скалы Катутау и 700-летняя ива"},
    {"id":136931,"title":"Из Алматы — к озеру Иссык и Медвежьему водопаду"},
    {"id":138507,"title":"Казахстанский Марс и бирюзовый Бартогай — из Алматы"},
]

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json',
}

PRICES_FILE = 'prices.json'
NOTIFICATIONS_FILE = 'sent_notifications.json'


def get_current_price(excursion_id, retries=3, delay=5):
    """Получить текущую цену экскурсии через API Tripster."""
    page_url = f'https://experience.tripster.ru/experience/{excursion_id}/'
    api_url = f'https://experience.tripster.ru/api/web/v2/experiences/{excursion_id}/'
    
    session = requests.Session()
    session.get(page_url, headers={'User-Agent': HEADERS['User-Agent']})
    
    for i in range(retries):
        try:
            resp = session.get(api_url, headers={**HEADERS, 'Referer': page_url}, timeout=10)
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    price_data = data.get('price', {})
                    return {
                        'value': price_data.get('value'),
                        'currency': price_data.get('currency'),
                        'unit_string': price_data.get('unit_string'),
                        'value_string': price_data.get('value_string'),
                        'discount': price_data.get('discount'),
                    }
                except json.JSONDecodeError:
                    print(f"[{excursion_id}] ⚠️ Ошибка декодирования JSON. Повторная попытка {i+1}/{retries}...")
            elif resp.status_code == 404:
                print(f"[{excursion_id}] ⚠️ Экскурсия не найдена (404). Возможно, удалена.")
                return None
            else:
                print(f"[{excursion_id}] ⚠️ API вернул статус {resp.status_code}. Повторная попытка {i+1}/{retries}...")
            
            time.sleep(delay)
        except Exception as e:
            print(f"[{excursion_id}] ⚠️ Ошибка при получении данных: {e}. Повторная попытка {i+1}/{retries}...")
            time.sleep(delay)
    print(f"[{excursion_id}] ❌ Все {retries} попыток получить данные завершились неудачей.")
    return None # Возвращаем None, если все попытки провалились


def get_github_file_sha(filename):
    """Получить SHA текущего файла в GitHub."""
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return None
    
    try:
        owner, repo = GITHUB_REPO.split('/')
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{filename}"
        headers = {
            'Authorization': f'token {GITHUB_TOKEN}',
            'Accept': 'application/vnd.github.v3+json'
        }
        resp = requests.get(url, headers=headers)
        if resp.status_code == 200:
            return resp.json().get('sha')
    except Exception as e:
        print(f"Ошибка при получении SHA: {e}")
    
    return None


def load_last_prices():
    """Загрузить последние сохранённые цены из GitHub."""
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return {}
    
    try:
        owner, repo = GITHUB_REPO.split('/')
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{PRICES_FILE}"
        headers = {
            'Authorization': f'token {GITHUB_TOKEN}',
            'Accept': 'application/vnd.github.v3.raw'
        }
        resp = requests.get(url, headers=headers)
        if resp.status_code == 200:
            return json.loads(resp.text)
    except Exception as e:
        print(f"Ошибка при загрузке цен из GitHub: {e}")
    
    return {}


def load_sent_notifications():
    """Загрузить историю отправленных уведомлений из GitHub."""
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return {}
    
    try:
        owner, repo = GITHUB_REPO.split('/')
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{NOTIFICATIONS_FILE}"
        headers = {
            'Authorization': f'token {GITHUB_TOKEN}',
            'Accept': 'application/vnd.github.v3.raw'
        }
        resp = requests.get(url, headers=headers)
        if resp.status_code == 200:
            return json.loads(resp.text)
    except Exception as e:
        print(f"Ошибка при загрузке уведомлений из GitHub: {e}")
    
    return {}


def save_prices_to_github(prices_data):
    """Сохранить текущие цены в GitHub через API."""
    if not GITHUB_TOKEN or not GITHUB_REPO:
        print("GitHub не настроен")
        return False
    
    try:
        owner, repo = GITHUB_REPO.split('/')
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{PRICES_FILE}"
        
        headers = {
            'Authorization': f'token {GITHUB_TOKEN}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        # Получить SHA текущего файла
        sha = get_github_file_sha(PRICES_FILE)
        
        # Кодировать содержимое
        content = base64.b64encode(
            json.dumps(prices_data, ensure_ascii=False, indent=2).encode()
        ).decode()
        
        payload = {
            'message': 'Update prices from monitoring',
            'content': content,
        }
        
        if sha:
            payload['sha'] = sha
        
        resp = requests.put(url, headers=headers, json=payload)
        
        if resp.status_code in [200, 201]:
            print(f"✅ Цены успешно сохранены в GitHub")
            return True
        else:
            print(f"❌ Ошибка при сохранении в GitHub: {resp.status_code}")
            print(f"Ответ: {resp.text}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка при сохранении цен в GitHub: {e}")
        return False


def save_sent_notifications_to_github(notifications_data):
    """Сохранить историю отправленных уведомлений в GitHub через API."""
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return False
    
    try:
        owner, repo = GITHUB_REPO.split('/')
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{NOTIFICATIONS_FILE}"
        
        headers = {
            'Authorization': f'token {GITHUB_TOKEN}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        # Получить SHA текущего файла
        sha = get_github_file_sha(NOTIFICATIONS_FILE)
        
        # Кодировать содержимое
        content = base64.b64encode(
            json.dumps(notifications_data, ensure_ascii=False, indent=2).encode()
        ).decode()
        
        payload = {
            'message': 'Update sent notifications',
            'content': content,
        }
        
        if sha:
            payload['sha'] = sha
        
        resp = requests.put(url, headers=headers, json=payload)
        return resp.status_code in [200, 201]
            
    except Exception as e:
        print(f"❌ Ошибка при сохранении уведомлений в GitHub: {e}")
        return False


def send_telegram_message(text):
    """Отправить сообщение в Telegram."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram не настроен")
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': text,
        'parse_mode': 'HTML',
    }
    resp = requests.post(url, data=payload)
    return resp.status_code == 200


def format_price_change_message(excursion, old_price, new_price):
    """Сформировать сообщение об изменении цены."""
    old_val = old_price['value'] if old_price else "неизвестно"
    new_val = new_price['value']
    
    direction = ""
    if old_price and old_price['value'] is not None:
        if new_val > old_price['value']:
            direction = "📈 Цена выросла!"
        elif new_val < old_price['value']:
            direction = "📉 Цена снизилась!"
        else:
            direction = "🔄 Цена изменилась"
    
    page_url = f"https://experience.tripster.ru/experience/{excursion['id']}/"
    
    msg = f"""{direction}

<b>Экскурсия:</b> {excursion['title']}

<b>Была:</b> {old_val} ₽
<b>Стала:</b> {new_val} ₽"""

    if new_price.get('discount'):
        discount = new_price['discount']
        if discount.get('value'):
            msg += f"\n<b>Скидка:</b> {int(discount['value'] * 100)}% (до {discount.get('expiration_date', '?')})"
        if discount.get('original_price'):
            msg += f"\n<b>Цена без скидки:</b> {discount['original_price']} ₽"

    msg += f"\n\n🔗 <a href='{page_url}'>Открыть на Tripster</a>"
    return msg


def main():
    print("=" * 80)
    print("Запуск мониторинга цен Tripster")
    print("=" * 80)
    
    last_prices = load_last_prices()
    sent_notifications = load_sent_notifications()
    is_first_run = len(last_prices) == 0
    
    print(f"Загружено {len(last_prices)} сохранённых цен")
    print(f"Загружено {len(sent_notifications)} отправленных уведомлений")
    
    changes_made = False

    for excursion in EXCURSIONS:
        eid = str(excursion['id'])
        try:
            current_price = get_current_price(excursion["id"])
            if current_price is None:
                continue # Пропускаем экскурсию, если не удалось получить данные после всех попыток
            old_price = last_prices.get(eid)

            if old_price is None:
                # Первый запуск для этой экскурсии
                last_prices[eid] = current_price
                changes_made = True
                print(f"[{excursion['id']}] ✨ Первый запуск. Цена: {current_price['value']} ₽")
                
            elif current_price['value'] != old_price['value']:
                # Цена изменилась. Уведомляем о каждом переходе между
                # двумя последними проверками, даже если новая цена уже
                # встречалась раньше (например, 3750 → 5500 → 3750 → 5500).
                msg = format_price_change_message(excursion, old_price, current_price)
                if send_telegram_message(msg):
                    print(f"[{excursion['id']}] ✅ Цена изменилась: {old_price['value']} → {current_price['value']}. Уведомление отправлено.")
                else:
                    print(f"[{excursion['id']}] ⚠️ Ошибка отправки уведомления в Telegram; повторим на следующем запуске")
                    # Не сохраняем новую цену: следующий запуск повторит уведомление.
                    continue

                last_prices[eid] = current_price
                changes_made = True
                
            else:
                # Цена не изменилась, но проверим скидку
                old_discount = old_price.get('discount') or {}
                new_discount = current_price.get('discount') or {}
                
                # Сравниваем только значимые поля скидки
                old_discount_str = json.dumps(old_discount, sort_keys=True)
                new_discount_str = json.dumps(new_discount, sort_keys=True)
                
                if old_discount_str != new_discount_str:
                    # Скидка изменилась
                    # Создаем ключ только на основе значимых полей скидки
                    discount_value = new_discount.get('value')
                    discount_expiration = new_discount.get('expiration_date')
                    discount_key = f"{eid}_discount_{discount_value}_{discount_expiration}"
                    if discount_key not in sent_notifications:
                        page_url = f"https://experience.tripster.ru/experience/{excursion['id']}/"
                        msg = f"ℹ️ Изменились условия скидки!\n\n"
                        msg += f"<b>Экскурсия:</b> {excursion['title']}\n"
                        msg += f"<b>Цена:</b> {current_price['value']} ₽\n"
                        if new_discount.get('value'):
                            msg += f"<b>Скидка:</b> {int(new_discount['value'] * 100)}% (до {new_discount.get('expiration_date', '?')})\n"
                        elif old_discount.get('value'):
                            msg += f"<b>Скидка снята</b>\n"
                        if new_discount.get('original_price'):
                            msg += f"<b>Цена без скидки:</b> {new_discount['original_price']} ₽\n"
                        msg += f"\n🔗 <a href='{page_url}'>Открыть на Tripster</a>"
                        
                        if send_telegram_message(msg):
                            print(f"[{excursion['id']}] ✅ Скидка изменилась. Уведомление отправлено.")
                            sent_notifications[discount_key] = datetime.now().isoformat()
                        else:
                            print(f"[{excursion['id']}] ⚠️ Ошибка отправки уведомления в Telegram; повторим на следующем запуске")
                            # Не сохраняем новую скидку: следующий запуск повторит уведомление.
                            continue
                    else:
                        print(f"[{excursion['id']}] 🔄 Уведомление об этой скидке уже отправлено. Дубликат пропущен.")
                    
                    last_prices[eid] = current_price
                    changes_made = True
                else:
                    # Ничего не изменилось
                    last_prices[eid] = current_price
                    print(f"[{excursion['id']}] ✓ Цена не изменилась: {current_price['value']} ₽")

        except Exception as e:
            error_msg = f"⚠️ Ошибка при обработке экскурсии {excursion['id']}: {str(e)}"
            print(error_msg)
            # Не отправляем в Telegram, чтобы избежать спама при временных сбоях
            # send_telegram_message(error_msg)

    # Сохранить обновлённые цены ВСЕГДА
    # (даже если изменений нет, нужно обновить цены на случай если они устарели)
    print("\n💾 Сохраняю текущие цены...")
    if save_prices_to_github(last_prices):
        print("✅ Цены успешно сохранены")
    else:
        print("❌ Ошибка при сохранении цен")

    # Сохранить историю отправленных уведомлений
    print("💾 Сохраняю историю уведомлений...")
    if save_sent_notifications_to_github(sent_notifications):
        print("✅ История уведомлений успешно сохранена")
    else:
        print("❌ Ошибка при сохранении истории уведомлений")

    if is_first_run:
        # Отправить сводку при первом запуске
        summary = "🔔 Мониторинг запущен на GitHub Actions!\n\n<b>Отслеживаемые экскурсии:</b>\n\n"
        for excursion in EXCURSIONS:
            eid = str(excursion['id'])
            price = last_prices.get(eid, {})
            page_url = f"https://experience.tripster.ru/experience/{excursion['id']}/"
            summary += f"• <a href='{page_url}'>{excursion['title'][:50]}</a>\n"
            summary += f"  Цена: {price.get('value', '?')} ₽"
            if price.get('discount') and price['discount'].get('value'):
                summary += f" (скидка {int(price['discount']['value'] * 100)}%)"
            summary += "\n\n"
        summary += "Проверка каждые 15 минут."
        send_telegram_message(summary)
        print("Первый запуск. Сводка отправлена.")
    
    print("=" * 80)
    print("Мониторинг завершён")
    print("=" * 80)


if __name__ == "__main__":
    main()
