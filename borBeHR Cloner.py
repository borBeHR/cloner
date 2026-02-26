#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
 ░█████╗░██╗░░░░░░█████╗░███╗░░██╗███████╗██████╗░
 ██╔══██╗██║░░░░░██╔══██╗████╗░██║██╔════╝██╔══██╗
 ██║░░╚═╝██║░░░░░██║░░██║██╔██╗██║█████╗░░██████╔╝
 ██║░░██╗██║░░░░░██║░░██║██║╚████║██╔══╝░░██╔══██╗
 ╚█████╔╝███████╗╚█████╔╝██║░╚███║███████╗██║░░██║
 ░╚════╝░╚══════╝░╚════╝░╚═╝░░╚══╝╚══════╝╚═╝░░╚═╝

                 Разработчик: borBeHR
              Discord сервер: https://discord.gg/uR7SXf9EbY
"""

import sys
import os
import platform
import time
import asyncio
from colorama import Fore, init, Style

# Инициализация colorama для цветного вывода
init(autoreset=True)

# ------------------------------------------------------------
# Фикс для Python 3.13+ (эмуляция модуля cgi)
# ------------------------------------------------------------
if sys.version_info >= (3, 13):
    import types
    cgi = types.ModuleType('cgi')
    def escape(s, quote=False):
        return str(s)
    cgi.escape = escape
    sys.modules['cgi'] = cgi

# ------------------------------------------------------------
# Функция для изменения заголовка консоли (только Windows)
# ------------------------------------------------------------
def set_console_title(title: str):
    """Устанавливает заголовок окна консоли в Windows"""
    if platform.system() == "Windows":
        try:
            import ctypes
            ctypes.windll.kernel32.SetConsoleTitleW(title)
        except Exception:
            pass  # игнорируем ошибки

# ------------------------------------------------------------
# Импорты Discord
# ------------------------------------------------------------
import discord
from discord.ext import commands

# ------------------------------------------------------------
# Вспомогательные функции для красивого вывода
# ------------------------------------------------------------
def print_add(message):
    print(f'{Fore.GREEN}[+]{Style.RESET_ALL} {message}')

def print_delete(message):
    print(f'{Fore.BLUE}[-]{Style.RESET_ALL} {message}')

def print_warning(message):
    print(f'{Fore.RED}[WARNING]{Style.RESET_ALL} {message}')

def print_error(message):
    print(f'{Fore.RED}[ERROR]{Style.RESET_ALL} {message}')

# ------------------------------------------------------------
# Основной класс клонирования
# ------------------------------------------------------------
class Clone:
    @staticmethod
    async def roles_delete(guild_to: discord.Guild):
        protected_roles = ["**", "Akemi", "Giveaway", "MEE6", "Carl-bot", "Dyno", "JuniperBot", "UnbelievaBoat", "Minerea", "LavaDev | BOT", "NukeFake", "GPT-ШАБЛОНЫ"]
        
        for role in guild_to.roles:
            try:
                if (role.name != "@everyone" and 
                    role.name not in protected_roles and
                    not role.managed):
                    
                    await role.delete()
                    print_delete(f"Удалена Роль: {role.name}")
                else:
                    print_warning(f"Пропущена защищенная роль: {role.name}")
            except discord.Forbidden:
                print_error(f"Ошибка удаления роли: {role.name} (нет прав)")
            except discord.HTTPException:
                print_error(f"Не удается удалить роль: {role.name}")

    @staticmethod
    async def roles_create(guild_to: discord.Guild, guild_from: discord.Guild):
        skip_roles = ["**", "Akemi", "Giveaway", "MEE6", "Carl-bot", "Dyno", "JuniperBot", "UnbelievaBoat", "Minerea", "LavaDev | BOT", "NukeFake", "GPT-ШАБЛОНЫ"]
        
        current_roles_count = len(guild_to.roles)
        max_roles = 250
        available_slots = max_roles - current_roles_count
        
        print(Fore.CYAN + f"[INFO] Доступно слотов для ролей: {available_slots}")
        
        if available_slots <= 0:
            print_error("На сервере достигнут лимит ролей (250)! Невозможно создать новые роли.")
            return
        
        roles_to_copy = []
        for role in guild_from.roles:
            if (role.name != "@everyone" and 
                role.name not in skip_roles and 
                not role.managed and
                not role.is_bot_managed()):
                roles_to_copy.append(role)
        
        roles_to_copy.sort(key=lambda x: (x.permissions.administrator, x.position), reverse=True)
        roles_to_copy = roles_to_copy[:available_slots]
        
        created_count = 0
        print(Fore.YELLOW + "[INFO] Создание ролей...")
        
        for i, role in enumerate(roles_to_copy):
            try:
                clean_name = role.name
                clean_name = clean_name.replace("`", "").replace("*", "").replace("_", "").replace("|", "")
                if len(clean_name) > 100:
                    clean_name = clean_name[:97] + "..."
                
                await guild_to.create_role(
                    name=clean_name,
                    permissions=role.permissions,
                    colour=role.colour,
                    hoist=role.hoist,
                    mentionable=role.mentionable
                )
                print_add(f"Создана Роль: {clean_name}")
                created_count += 1
                    
            except discord.HTTPException as e:
                if "Maximum number of roles" in str(e):
                    print_error(f"Достигнут лимит ролей на сервере! Создано: {created_count}")
                    break
                elif "429" in str(e) or "Too Many Requests" in str(e):
                    print_warning("Rate Limit! Ждем 15 секунд...")
                    await asyncio.sleep(15)
                    try:
                        await guild_to.create_role(
                            name=clean_name,
                            permissions=role.permissions,
                            colour=role.colour,
                            hoist=role.hoist,
                            mentionable=role.mentionable
                        )
                        print_add(f"Создана Роль: {clean_name} (после ожидания)")
                        created_count += 1
                    except:
                        print_error(f"Не удалось создать роль после ожидания: {clean_name}")
                        continue
                elif "Invalid Form Body" in str(e):
                    print_error(f"Некорректное название роли: {role.name}")
                else:
                    print_error(f"Пропуск роли {role.name}: {str(e)}")
            except Exception as e:
                print_error(f"Ошибка создания роли {role.name}: {str(e)}")
        
        print(Fore.CYAN + f"[INFO] Всего создано ролей: {created_count}/{len(roles_to_copy)}")

    @staticmethod
    async def channels_delete(guild_to: discord.Guild):
        print(Fore.YELLOW + "[INFO] Удаление каналов...")
        for i, channel in enumerate(guild_to.channels):
            try:
                await channel.delete()
                print_delete(f"Удаление канала: {channel.name}")
            except discord.Forbidden:
                print_error(f"Ошибка удаления канала: {channel.name}")
            except discord.HTTPException:
                print_error(f"Невозможно удалить канал: {channel.name}")

    @staticmethod
    async def categories_create(guild_to: discord.Guild, guild_from: discord.Guild):
        channels = guild_from.categories
        print(Fore.YELLOW + "[INFO] Создание категорий...")
        for i, channel in enumerate(channels):
            try:
                overwrites_to = {}
                for key, value in channel.overwrites.items():
                    role = discord.utils.get(guild_to.roles, name=key.name)
                    if role is not None:
                        overwrites_to[role] = value
                new_channel = await guild_to.create_category(
                    name=channel.name,
                    overwrites=overwrites_to)
                await new_channel.edit(position=channel.position)
                print_add(f"Создана категория: {channel.name}")
            except Exception as e:
                print_error(f"Ошибка при создании категории {channel.name}: {str(e)}")

    @staticmethod
    async def channels_create(guild_to: discord.Guild, guild_from: discord.Guild):
        print(Fore.YELLOW + "[INFO] Создание текстовых каналов...")
        category = None
        for i, channel_text in enumerate(guild_from.text_channels):
            try:
                for category in guild_to.categories:
                    try:
                        if category.name == channel_text.category.name:
                            break
                    except AttributeError:
                        category = None
                        break

                overwrites_to = {}
                for key, value in channel_text.overwrites.items():
                    role = discord.utils.get(guild_to.roles, name=key.name)
                    if role is not None:
                        overwrites_to[role] = value
                
                try:
                    new_channel = await guild_to.create_text_channel(
                        name=channel_text.name,
                        overwrites=overwrites_to,
                        position=channel_text.position,
                        topic=channel_text.topic,
                        slowmode_delay=channel_text.slowmode_delay,
                        nsfw=channel_text.nsfw)
                except:
                    new_channel = await guild_to.create_text_channel(
                        name=channel_text.name,
                        overwrites=overwrites_to,
                        position=channel_text.position)
                
                if category is not None:
                    await new_channel.edit(category=category)
                print_add(f"Создан текстовый канал: {channel_text.name}")
            except Exception as e:
                print_error(f"Ошибка создания текстового канала {channel_text.name}: {str(e)}")

        print(Fore.YELLOW + "[INFO] Создание голосовых каналов...")
        for i, channel_voice in enumerate(guild_from.voice_channels):
            try:
                for category in guild_to.categories:
                    try:
                        if category.name == channel_voice.category.name:
                            break
                    except AttributeError:
                        category = None
                        break

                overwrites_to = {}
                for key, value in channel_voice.overwrites.items():
                    role = discord.utils.get(guild_to.roles, name=key.name)
                    if role is not None:
                        overwrites_to[role] = value
                
                try:
                    new_channel = await guild_to.create_voice_channel(
                        name=channel_voice.name,
                        overwrites=overwrites_to,
                        position=channel_voice.position,
                        bitrate=channel_voice.bitrate,
                        user_limit=channel_voice.user_limit)
                except:
                    new_channel = await guild_to.create_voice_channel(
                        name=channel_voice.name,
                        overwrites=overwrites_to,
                        position=channel_voice.position)
                
                if category is not None:
                    await new_channel.edit(category=category)
                print_add(f"Создан голосовой канал: {channel_voice.name}")
            except Exception as e:
                print_error(f"Ошибка создания голосового канала {channel_voice.name}: {str(e)}")

    @staticmethod
    async def emojis_delete(guild_to: discord.Guild):
        for emoji in guild_to.emojis:
            try:
                await emoji.delete()
                print_delete(f"Удалена Emoji: {emoji.name}")
            except discord.Forbidden:
                print_error(f"Ошибка удаления Emoji: {emoji.name}")
            except discord.HTTPException:
                print_error(f"Невозможно удалить Emoji: {emoji.name}")

    @staticmethod
    async def emojis_create(guild_to: discord.Guild, guild_from: discord.Guild):
        for i, emoji in enumerate(guild_from.emojis):
            try:
                emoji_image = await emoji.url.read()
                await guild_to.create_custom_emoji(
                    name=emoji.name,
                    image=emoji_image)
                print_add(f"Создано Emoji: {emoji.name}")
            except discord.Forbidden:
                print_error(f"Невозможно создать Emoji: {emoji.name}")
            except discord.HTTPException:
                print_error(f"Невозможно создать Emoji: {emoji.name}")

    @staticmethod
    async def guild_edit(guild_to: discord.Guild, guild_from: discord.Guild):
        try:
            try:
                icon_image = await guild_from.icon_url.read()
            except:
                icon_image = None
            await guild_to.edit(name=guild_from.name)
            if icon_image is not None:
                try:
                    await guild_to.edit(icon=icon_image)
                    print_add(f"Изменен значок сервера: {guild_to.name}")
                except:
                    print_error(f"Ошибка изменения значка сервера: {guild_to.name}")
        except discord.Forbidden:
            print_error(f"Ошибка изменения значка сервера: {guild_to.name}")

# ------------------------------------------------------------
# Основная функция клиента Discord
# ------------------------------------------------------------
async def cloner_task(token, source_id, target_id):
    client = discord.Client()

    @client.event
    async def on_ready():
        print(Fore.GREEN + f"Вход с аккаунта: {client.user}")
        print("Клонирование началось")
        
        try:
            guild_from = client.get_guild(int(source_id))
            guild_to = client.get_guild(int(target_id))
            
            if not guild_from:
                print_error(f"Не удалось найти сервер-источник с ID {source_id}")
                await client.close()
                return
            if not guild_to:
                print_error(f"Не удалось найти целевой сервер с ID {target_id}")
                await client.close()
                return
            
            print(Fore.CYAN + f"Начинаем клонирование...")
            print(Fore.CYAN + f"Источник: {guild_from.name}")
            print(Fore.CYAN + f"Цель: {guild_to.name}")
            
            await Clone.guild_edit(guild_to, guild_from)
            await Clone.roles_delete(guild_to)
            await Clone.channels_delete(guild_to)
            await Clone.roles_create(guild_to, guild_from)
            await Clone.categories_create(guild_to, guild_from)
            await Clone.channels_create(guild_to, guild_from)
            
            print(Fore.BLUE + r"""


                                            ░█████╗░██╗░░░░░░█████╗░███╗░░██╗███████╗██████╗░
                                            ██╔══██╗██║░░░░░██╔══██╗████╗░██║██╔════╝██╔══██╗
                                            ██║░░╚═╝██║░░░░░██║░░██║██╔██╗██║█████╗░░██║░░██║
                                            ██║░░██╗██║░░░░░██║░░██║██║╚████║██╔══╝░░██║░░██║
                                            ╚█████╔╝███████╗╚█████╔╝██║░╚███║███████╗██████╔╝
                                            ░╚════╝░╚══════╝░╚════╝░╚═╝░░╚══╝╚══════╝╚═════╝░

            """ + Style.RESET_ALL)
            print(Fore.GREEN + "Клонирование завершено успешно!")
            
        except Exception as e:
            print_error(f"Произошла ошибка: {str(e)}")
            import traceback
            traceback.print_exc()
        
        await asyncio.sleep(5)
        await client.close()

    try:
        await client.start(token)
    except Exception as e:
        print_error(f"Ошибка запуска: {str(e)}")
        print(Fore.YELLOW + "Возможные причины:")
        print("- Неверный токен")
        print("- Отсутствие интернет-соединения")
        print("- Блокировка со стороны Discord")

# ------------------------------------------------------------
# Основная точка входа
# ------------------------------------------------------------
def main():
    # Очистка экрана
    os.system("clear" if platform.system() != "Windows" else "cls")
    
    # Установка заголовка окна
    set_console_title("borBeHR Cloner")
    
    print(Fore.MAGENTA + r"""

                                    ░█████╗░██╗░░░░░░█████╗░███╗░░██╗███████╗██████╗░
                                    ██╔══██╗██║░░░░░██╔══██╗████╗░██║██╔════╝██╔══██╗
                                    ██║░░╚═╝██║░░░░░██║░░██║██╔██╗██║█████╗░░██████╔╝
                                    ██║░░██╗██║░░░░░██║░░██║██║╚████║██╔══╝░░██╔══██╗
                                    ╚█████╔╝███████╗╚█████╔╝██║░╚███║███████╗██║░░██║
                                    ░╚════╝░╚══════╝░╚════╝░╚═╝░░╚══╝╚══════╝╚═╝░░╚═╝
    """ + Style.RESET_ALL)
    print(Fore.CYAN + "                                             Разработчик: borBeHR")
    print(Fore.CYAN + "                            Discord сервер: https://discord.gg/uR7SXf9EbY\n" + Style.RESET_ALL)

    print(Fore.YELLOW + "Внимание: Используется пользовательский аккаунт (user account)")
    print(Fore.RED + "Это может быть нарушением условий использования Discord!\n" + Style.RESET_ALL)

    token = input('1. Введите токен аккаунта:\n >> ').strip()
    source_id = input('2. ID сервера который нужно скопировать:\n >> ').strip()
    target_id = input('3. ID сервера куда нужно вставить:\n >> ').strip()

    print()
    print()

    try:
        asyncio.run(cloner_task(token, source_id, target_id))
    except Exception as e:
        print_error(f"Критическая ошибка: {e}")
    finally:
        input("\nНажмите ENTER для выхода...")

if __name__ == "__main__":
    main()
