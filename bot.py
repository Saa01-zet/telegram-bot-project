#!/usr/bin/env python3
import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Токен бота (твой токен)
TOKEN = "8256180076:AAEMCq2NXwzRB7umjZlZZr0jcZg-JlbHHqc"

# Хранилище задач (в реальном проекте лучше использовать БД)
tasks = {}
user_task_counters = {}


def get_next_task_id(user_id):
    """Возвращает следующий доступный ID для задачи пользователя"""
    if user_id not in user_task_counters:
        user_task_counters[user_id] = 1
    else:
        user_task_counters[user_id] += 1
    return user_task_counters[user_id]


def get_user_tasks(user_id):
    """Возвращает список задач пользователя"""
    if user_id not in tasks:
        tasks[user_id] = []
    return tasks[user_id]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Приветственное сообщение и список команд"""
    user = update.effective_user
    welcome_text = (
        f"👋 Привет, {user.first_name}!\n\n"
        "Я бот-менеджер задач. Вот что я умею:\n\n"
        "/add <задача> - добавить новую задачу\n"
        "/tasks - показать все задачи\n"
        "/done <номер> - отметить задачу выполненной\n"
        "/delete <номер> - удалить задачу\n"
        "/stats - статистика по задачам\n"
        "/help - показать это сообщение"
    )
    await update.message.reply_text(welcome_text)


async def add_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавляет новую задачу"""
    user_id = update.effective_user.id
    task_text = ' '.join(context.args)

    if not task_text:
        await update.message.reply_text(
            "❌ Пожалуйста, укажите задачу. Например:\n/add Сделать домашку"
        )
        return

    user_tasks = get_user_tasks(user_id)
    task_id = get_next_task_id(user_id)

    user_tasks.append({
        'id': task_id,
        'text': task_text,
        'completed': False
    })

    await update.message.reply_text(f"✅ Задача добавлена! (ID: {task_id})")


async def show_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает все задачи пользователя"""
    user_id = update.effective_user.id
    user_tasks = get_user_tasks(user_id)

    if not user_tasks:
        await update.message.reply_text(
            "📭 У вас пока нет задач. Добавьте первую через /add"
        )
        return

    response = "📋 **Ваши задачи:**\n\n"
    for task in user_tasks:
        status = "✅" if task['completed'] else "⭕"
        response += f"{task['id']}. {status} {task['text']}\n"

    await update.message.reply_text(response, parse_mode='Markdown')


async def done_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмечает задачу выполненной"""
    user_id = update.effective_user.id
    user_tasks = get_user_tasks(user_id)

    if not context.args:
        await update.message.reply_text(
            "❌ Укажите номер задачи. Например:\n/done 2"
        )
        return

    try:
        task_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Номер задачи должен быть числом")
        return

    # Ищем задачу с указанным ID
    for task in user_tasks:
        if task['id'] == task_id:
            if task['completed']:
                await update.message.reply_text(
                    f"❓ Задача '{task['text']}' уже была выполнена"
                )
                return

            task['completed'] = True
            await update.message.reply_text(
                f"✅ Задача '{task['text']}' выполнена!"
            )
            return

    await update.message.reply_text(f"❌ Задача с номером {task_id} не найдена")


async def delete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Удаляет задачу"""
    user_id = update.effective_user.id
    user_tasks = get_user_tasks(user_id)

    if not context.args:
        await update.message.reply_text(
            "❌ Укажите номер задачи. Например:\n/delete 1"
        )
        return

    try:
        task_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Номер задачи должен быть числом")
        return

    for i, task in enumerate(user_tasks):
        if task['id'] == task_id:
            deleted_task = user_tasks.pop(i)
            await update.message.reply_text(
                f"🗑️ Задача '{deleted_task['text']}' удалена"
            )
            return

    await update.message.reply_text(f"❌ Задача с номером {task_id} не найдена")


async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает статистику по задачам"""
    user_id = update.effective_user.id
    user_tasks = get_user_tasks(user_id)

    total = len(user_tasks)
    completed = sum(1 for task in user_tasks if task['completed'])
    remaining = total - completed

    stats_text = (
        "📊 **Статистика задач**\n\n"
        f"📝 Всего задач: {total}\n"
        f"✅ Выполнено: {completed}\n"
        f"⏳ Осталось: {remaining}"
    )

    await update.message.reply_text(stats_text, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает справку"""
    await start(update, context)  # Используем то же сообщение, что и /start


def main():
    """Запуск бота"""
    print("🚀 Запуск бота...")
    print(f"✅ Токен: {TOKEN[:10]}...")

    app = ApplicationBuilder().token(TOKEN).build()

    # Регистрируем обработчики команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("add", add_task))
    app.add_handler(CommandHandler("tasks", show_tasks))
    app.add_handler(CommandHandler("done", done_task))
    app.add_handler(CommandHandler("delete", delete_task))
    app.add_handler(CommandHandler("stats", show_stats))

    print("✅ Бот готов к работе!")
    app.run_polling()


if __name__ == "__main__":
    main()