import os
import json
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ▶️ Cargar variables desde las Variables de Entorno de Railway
TOKEN = os.getenv("BOT_TOKEN")
GRUPO_ID_ENV = os.getenv("GRUPO_ID")
PROPIETARIO_ID_ENV = os.getenv("PROPIETARIO_ID")
GRUPO_ENLACE = os.getenv("GRUPO_ENLACE", "")
DATA_FILE = os.getenv("DATA_FILE", "/data/usuarios.txt")

if not TOKEN:
    raise ValueError("❌ No se encontró la variable de entorno BOT_TOKEN en Railway.")

if not GRUPO_ID_ENV:
    raise ValueError("❌ No se encontró la variable de entorno GRUPO_ID en Railway.")

if not PROPIETARIO_ID_ENV:
    raise ValueError("❌ No se encontró la variable de entorno PROPIETARIO_ID en Railway.")

GRUPO_ID = int(GRUPO_ID_ENV)
PROPIETARIO_ID = int(PROPIETARIO_ID_ENV)

# 🤖 Inicializar instancia del bot
bot = telebot.TeleBot(TOKEN)

# 👑 Lista de administradores por ID de Telegram
ADMINS = [PROPIETARIO_ID]

# ⚙️ Configuración de bienvenida
CREDITOS_REGALO = 25


def usuario_en_grupo(user_id):
    try:
        miembro = bot.get_chat_member(GRUPO_ID, user_id)
        return miembro.status in ["member", "administrator", "creator"]
    except Exception:
        return False


# ===========================
# /start
# ===========================
@bot.message_handler(commands=["start"])
def send_welcome(message):
    user_id = message.from_user.id
    username = message.from_user.username or "SinUsername"
    registrado = False
    creditos = 0

    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 3 and str(user_id) == parts[0]:
                    registrado = True
                    creditos = parts[2]
                    break

    markup = InlineKeyboardMarkup()

    if not registrado:
        btn_registrar = InlineKeyboardButton("✨ 📥 Registrarme ¡Gratis! 🎁", callback_data="registrar")
        markup.add(btn_registrar)

    btn_creditos = InlineKeyboardButton("💎 💰 Ver mis créditos 📊", callback_data="ver_creditos")
    markup.add(btn_creditos)

    btn_mail = InlineKeyboardButton("📧 ⚡ BOTSPAM MAIL", callback_data="botspam_mail")
    btn_sms = InlineKeyboardButton("📱 ⚡ BOTSPAM SMS", callback_data="botspam_sms")
    markup.add(btn_mail, btn_sms)

    btn_comprar = InlineKeyboardButton("🛒 💳 Comprar créditos 🔥", url="https://t.me/JUANPER33Z")
    markup.add(btn_comprar)

    grupo_linea = (
        f"👉 [Haz clic aquí para unirte al Grupo]({GRUPO_ENLACE})\n\n"
        if GRUPO_ENLACE
        else "👉 Pide el enlace del grupo al administrador.\n\n"
    )

    texto_bienvenida = (
        f"¡Bienvenido de nuevo al **Bot Spam Mail & SMS**! 🤖\n\n"
        f"👤 **Usuario:** @{username}\n"
        f"🆔 **ID:** `{user_id}`\n"
        f"💳 **Créditos disponibles:** {creditos}\n\n"
        f"🌐 **Comunidad y más Bots:**\n"
        f"¿Quieres conocer todos los bots que tenemos disponibles? ¡Únete a nuestro grupo oficial!\n"
        f"{grupo_linea}"
        f"🛒 **Soporte y Ventas:**\n"
        f"Para adquirir más créditos contacta directamente a nuestro administrador de confianza: @JUANPER33Z ⚡️\n\n"
        f"📝 **¿Cómo usarlo?**\n"
        f"• Usa los botones de abajo para elegir **BOTSPAM MAIL** o **BOTSPAM SMS**.\n"
        f"• Ingresa el correo o número objetivo cuando el bot te lo solicite.\n"
        f"• Indica la cantidad de repeticiones (cada repetición cuesta 2 créditos)."
    )

    bot.send_message(
        message.chat.id,
        texto_bienvenida,
        reply_markup=markup,
        parse_mode="Markdown",
        disable_web_page_preview=True
    )


# ===========================
# 🔘 Botón: Registrarme
# ===========================
@bot.callback_query_handler(func=lambda call: call.data == "registrar")
def handle_register(call):
    bot.answer_callback_query(call.id)

    user_id = call.from_user.id
    username = call.from_user.username or "SinUsername"
    first_name = call.from_user.first_name or "Usuario"

    carpeta_datos = os.path.dirname(DATA_FILE)
    if carpeta_datos:
        os.makedirs(carpeta_datos, exist_ok=True)

    if not os.path.exists(DATA_FILE):
        open(DATA_FILE, "w").close()

    already_registered = False
    with open(DATA_FILE, "r") as f:
        for line in f:
            if str(user_id) in line:
                already_registered = True
                break

    if already_registered:
        bot.edit_message_text("📌 Ya estás registrado en el sistema.",
                              chat_id=call.message.chat.id,
                              message_id=call.message.message_id)
        return

    if not usuario_en_grupo(user_id):
        markup = InlineKeyboardMarkup()
        if GRUPO_ENLACE:
            btn_grupo = InlineKeyboardButton("🚀 👥 Unirse al Grupo Oficial ✨", url=GRUPO_ENLACE)
            markup.add(btn_grupo)
        btn_reintentar = InlineKeyboardButton("✨ 📥 Registrarme ¡Gratis! 🎁", callback_data="registrar")
        markup.add(btn_reintentar)

        enlace_texto = (
            f"1️⃣ Únete aquí: [Haz clic para unirte al Grupo]({GRUPO_ENLACE})\n"
            if GRUPO_ENLACE
            else "1️⃣ Únete primero a nuestro grupo oficial.\n"
        )

        bot.edit_message_text(
            f"⚠️ **¡Debes unirte al grupo oficial para recibir tus {CREDITOS_REGALO} créditos gratis!**\n\n"
            f"{enlace_texto}"
            f"2️⃣ Una vez dentro, pulsa nuevamente **Registrarme ¡Gratis!**.",
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="Markdown",
            disable_web_page_preview=True,
            reply_markup=markup
        )
        return

    # Guardar usuario con 25 créditos iniciales
    with open(DATA_FILE, "a") as f:
        f.write(f"{user_id},{username},{CREDITOS_REGALO}\n")

    # Mensaje al usuario recién registrado con botón para unirse al grupo
    markup = InlineKeyboardMarkup()
    if GRUPO_ENLACE:
        btn_grupo = InlineKeyboardButton("🚀 👥 Unirse al Grupo Oficial ✨", url=GRUPO_ENLACE)
        markup.add(btn_grupo)

    bot.edit_message_text(
        f"🎉 **¡Registro completado exitosamente!**\n\n"
        f"🎁 Has recibido un bono de bienvenida de **{CREDITOS_REGALO} créditos**.\n"
        f"💰 **Saldo actual:** {CREDITOS_REGALO} créditos.\n\n"
        f"📢 ¡Únete a nuestro grupo oficial para conocer nuestros otros bots y novedades!",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode="Markdown",
        reply_markup=markup if GRUPO_ENLACE else None
    )

    # 🚨 Alerta solo al Administrador sobre el nuevo registro
    for admin_id in ADMINS:
        try:
            bot.send_message(
                admin_id,
                f"🚨 **NUEVO USUARIO REGISTRADO**\n\n"
                f"👤 **Nombre:** {first_name}\n"
                f"🏷 **Username:** @{username}\n"
                f"🆔 **ID:** `{user_id}`\n"
                f"🎁 **Bono entregado:** {CREDITOS_REGALO} créditos",
                parse_mode="Markdown"
            )
        except Exception:
            pass


# ===========================
# 🔘 Botón: Ver mis créditos
# ===========================
@bot.callback_query_handler(func=lambda call: call.data == "ver_creditos")
def handle_ver_creditos(call):
    bot.answer_callback_query(call.id)

    user_id = call.from_user.id
    encontrado = False

    if not os.path.exists(DATA_FILE):
        bot.send_message(call.message.chat.id, "⚠️ No hay usuarios registrados aún.")
        return

    with open(DATA_FILE, "r") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) >= 3 and str(user_id) == parts[0]:
                creditos = parts[2]
                bot.send_message(call.message.chat.id, f"💰 Tienes {creditos} créditos.")
                encontrado = True
                break

    if not encontrado:
        bot.send_message(call.message.chat.id, "❌ No estás registrado.")


# ===========================
# 🔘 Botón: BOTSPAM MAIL
# ===========================
@bot.callback_query_handler(func=lambda call: call.data == "botspam_mail")
def handle_botspam_mail(call):
    bot.answer_callback_query(call.id)

    user_id = call.from_user.id
    encontrado = False

    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if str(user_id) == parts[0]:
                    if len(parts) >= 3:
                        creditos = int(parts[2])
                        if creditos >= 2:
                            encontrado = True
                    break

    if not encontrado:
        bot.send_message(call.message.chat.id, "❌ Necesitas estar registrado y tener al menos 2 créditos.")
        return

    bot.send_message(call.message.chat.id, "📧 Ingresa el mail al que quieres enviar el BOTSPAM MAIL:")
    bot.register_next_step_handler(call.message, procesar_botspam_mail)

# ===========================
# Procesar número para BOTSPAM MAIL
# ===========================
def procesar_botspam_mail(message):
    email = message.text.strip()
    user_id = message.from_user.id

    if "@" not in email or "." not in email:
        bot.send_message(message.chat.id, "❌ Ingresa un correo válido.")
        return

    bot.send_message(
        message.chat.id,
        "🔢 ¿Cuántas veces deseas repetir el proceso de mail?\n\n"
        "⚠️ Recuerda: cada repetición cuesta 2 créditos."
    )
    bot.register_next_step_handler(message, procesar_repeticiones_mail, email)

# ===========================
# 🔢 Procesar cantidad de repeticiones (mail)
# ===========================
def procesar_repeticiones_mail(message, email):
    user_id = message.from_user.id

    try:
        repeticiones = int(message.text.strip())
        if repeticiones <= 0:
            bot.send_message(message.chat.id, "❌ Ingresa un número válido mayor a 0.")
            return
    except:
        bot.send_message(message.chat.id, "❌ Ingresa un número válido.")
        return

    costo_total = repeticiones * 2

    creditos_actuales = 0
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 3 and str(user_id) == parts[0]:
                    creditos_actuales = int(parts[2])
                    break

    if creditos_actuales < costo_total:
        bot.send_message(
            message.chat.id,
            f"❌ No tienes suficientes créditos.\n"
            f"💰 Tienes {creditos_actuales}, pero necesitas {costo_total}."
        )
        return

    actualizar_creditos(user_id, -costo_total)

    bot.send_message(
        message.chat.id,
        f"💳 Se descontaron {costo_total} créditos. Iniciando BOTSPAM email {repeticiones} veces al mail {email}..."
    )

    ejecutar_proceso_mail(message.chat.id, email, repeticiones)

# ===========================
# 🚀 Ejecutar proceso mail
# ===========================
def ejecutar_proceso_mail(chat_id, email, repeats=1):
    bot.send_message(chat_id, "📡 Enviando Spam Mail...")

    for i in range(repeats):
        try:
            os.system(f'python mialspamer2026.py "{email}"')
            bot.send_message(chat_id, f"✅ MAIL {i + 1} completado.")
        except Exception as e:
            bot.send_message(chat_id, f"❌ Error en MAIL {i + 1}: {e}")

    bot.send_message(chat_id, "🎉 ¡Proceso de MAIL completado! Autor: @Juanper33z")

# ===========================
# 🔘 Botón: BOTSPAM SMS
# ===========================
@bot.callback_query_handler(func=lambda call: call.data == "botspam_sms")
def handle_botspam_sms(call):
    bot.answer_callback_query(call.id)

    user_id = call.from_user.id
    encontrado = False

    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if str(user_id) == parts[0]:
                    if len(parts) >= 3:
                        creditos = int(parts[2])
                        if creditos >= 2:
                            encontrado = True
                    break

    if not encontrado:
        bot.send_message(call.message.chat.id, "❌ Necesitas estar registrado y tener al menos 2 créditos.")
        return

    bot.send_message(call.message.chat.id, "📱 Ingresa el número al que quieres enviar el BOTSPAM SMS:")
    bot.register_next_step_handler(call.message, procesar_botspam_sms)


# ===========================
# 📱 Procesar número para BOTSPAM SMS
# ===========================
def procesar_botspam_sms(message):
    numero = message.text.strip()
    user_id = message.from_user.id

    if not numero.isdigit() or len(numero) < 8:
        bot.send_message(message.chat.id, "❌ Ingresa un número válido (solo dígitos, mínimo 8).")
        return

    bot.send_message(
        message.chat.id,
        "🔢 ¿Cuántas veces deseas repetir el proceso de SMS?\n\n"
        "⚠️ Recuerda: cada repetición cuesta 2 créditos."
    )
    bot.register_next_step_handler(message, procesar_repeticiones_sms, numero)


# ===========================
# 🔢 Procesar cantidad de repeticiones (SMS)
# ===========================
def procesar_repeticiones_sms(message, numero):
    user_id = message.from_user.id

    try:
        repeticiones = int(message.text.strip())
        if repeticiones <= 0:
            bot.send_message(message.chat.id, "❌ Ingresa un número válido mayor a 0.")
            return
    except:
        bot.send_message(message.chat.id, "❌ Ingresa un número válido.")
        return

    costo_total = repeticiones * 2

    creditos_actuales = 0
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 3 and str(user_id) == parts[0]:
                    creditos_actuales = int(parts[2])
                    break

    if creditos_actuales < costo_total:
        bot.send_message(
            message.chat.id,
            f"❌ No tienes suficientes créditos.\n"
            f"💰 Tienes {creditos_actuales}, pero necesitas {costo_total}."
        )
        return

    actualizar_creditos(user_id, -costo_total)

    bot.send_message(
        message.chat.id,
        f"💳 Se descontaron {costo_total} créditos. Iniciando BOTSPAM SMS {repeticiones} veces al número {numero}..."
    )

    ejecutar_proceso_sms(message.chat.id, numero, repeticiones)


# ===========================
# 🚀 Ejecutar proceso SMS
# ===========================
def ejecutar_proceso_sms(chat_id, numero, repeats=1):
    bot.send_message(chat_id, "📡 Enviando SMS...")

    for i in range(repeats):
        try:
            os.system(f'python SMS.py "{numero}"')
            bot.send_message(chat_id, f"✅ SMS {i + 1} completado.")
        except Exception as e:
            bot.send_message(chat_id, f"❌ Error en SMS {i + 1}: {e}")

    bot.send_message(chat_id, "🎉 ¡Proceso de SMS completado! Autor: @Juanper33z")

# ===========================
# /mis_creditos
# ===========================
@bot.message_handler(commands=["mis_creditos"])
def ver_creditos(message):
    user_id = message.from_user.id
    encontrado = False

    if not os.path.exists(DATA_FILE):
        bot.reply_to(message, "⚠️ No hay usuarios registrados aún.")
        return

    with open(DATA_FILE, "r") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) >= 3 and str(user_id) == parts[0]:
                creditos = parts[2]
                bot.reply_to(message, f"💰 Tienes {creditos} créditos.")
                encontrado = True
                break

    if not encontrado:
        bot.reply_to(message, "❌ No estás registrado. Usa /start para registrarte.")


# ===========================
# 🧮 Función para modificar créditos
# ===========================
def actualizar_creditos(user_id, cantidad):
    lineas = []
    actualizado = False

    with open(DATA_FILE, "r") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) >= 3 and str(user_id) == parts[0]:
                username = parts[1]
                creditos = int(parts[2]) + cantidad
                if creditos < 0:
                    creditos = 0
                lineas.append(f"{user_id},{username},{creditos}\n")
                actualizado = True
            else:
                lineas.append(line)

    if actualizado:
        with open(DATA_FILE, "w") as f:
            f.writelines(lineas)
    return actualizado


# ===========================
# /sumar_creditos y /restar_creditos (solo admins)
# ===========================
@bot.message_handler(commands=["sumar_creditos", "restar_creditos"])
def modificar_creditos(message):

    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "⛔ No tienes permiso para usar este comando.")
        return

    partes = message.text.split()

    if len(partes) != 3:
        bot.reply_to(
            message,
            "❌ Uso:\n/sumar_creditos @usuario 10\n/sumar_creditos 5504611412 10"
        )
        return

    objetivo = partes[1].replace("@", "")

    try:
        cantidad = int(partes[2])
    except ValueError:
        bot.reply_to(message, "❌ Cantidad inválida.")
        return

    if message.text.startswith("/restar_creditos"):
        cantidad = -cantidad

    if not os.path.exists(DATA_FILE):
        bot.reply_to(message, "⚠️ No hay usuarios registrados aún.")
        return

    with open(DATA_FILE, "r") as f:
        lineas = f.readlines()

    nuevas_lineas = []
    actualizado = False
    target_uid = None
    target_uname = ""
    nuevo_credito = 0

    for line in lineas:
        parts = line.strip().split(",")

        if len(parts) < 3:
            nuevas_lineas.append(line)
            continue

        uid, uname, creditos = parts

        if uid == objetivo or uname.lower() == objetivo.lower():

            nuevo_credito = max(0, int(creditos) + cantidad)

            nuevas_lineas.append(
                f"{uid},{uname},{nuevo_credito}\n"
            )

            actualizado = True
            target_uid = uid
            target_uname = uname

        else:
            nuevas_lineas.append(line)

    if actualizado:
        with open(DATA_FILE, "w") as f:
            f.writelines(nuevas_lineas)

        signo = "+" if cantidad > 0 else ""

        bot.send_message(
            message.chat.id,
            f"✅ **Operación exitosa**\n\n"
            f"👤 **Usuario:** @{target_uname} (`{target_uid}`)\n"
            f"📊 **Monto:** {signo}{cantidad} créditos\n"
            f"💰 **Nuevo saldo total:** {nuevo_credito} créditos.",
            parse_mode="Markdown"
        )

        if target_uid:
            try:
                if cantidad > 0:
                    bot.send_message(
                        target_uid,
                        f"🎉 ¡Tus créditos han sido actualizados!\n\n"
                        f"➕ Se han sumado {cantidad} créditos a tu cuenta.\n"
                        f"💰 Saldo actual: {nuevo_credito} créditos.\n\n"
                        f"🙏 ¡Gracias por tu compra!"
                    )
                else:
                    bot.send_message(
                        target_uid,
                        f"📉 Se han descontado {abs(cantidad)} créditos de tu cuenta.\n"
                        f"💰 Saldo actual: {nuevo_credito} créditos."
                    )
            except Exception:
                bot.send_message(message.chat.id, f"⚠️ No se pudo enviar el mensaje privado al usuario (posiblemente bloqueó el bot).")
    else:
        bot.send_message(
            message.chat.id,
            f"❌ Usuario o ID '{objetivo}' no encontrado."
        )


# ===========================
# /usuarios (solo admins)
# ===========================
@bot.message_handler(commands=["usuarios"])
def listar_usuarios(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "⛔ No tienes permiso para ver la lista.")
        return

    if not os.path.exists(DATA_FILE):
        bot.reply_to(message, "⚠️ No hay usuarios registrados aún.")
        return

    texto = "📋 Usuarios registrados:\n"
    with open(DATA_FILE, "r") as f:
        for line in f:
            uid, uname, cred = line.strip().split(",")
            texto += f"• @{uname} - {cred} créditos\n"

    bot.reply_to(message, texto)


# ===========================
# /anuncio (solo admins)
# ===========================
@bot.message_handler(commands=["anuncio"])
def anuncio_directo(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "⛔ No tienes permiso para usar este comando.")
        return

    partes = message.text.split(maxsplit=1)

    if len(partes) < 2:
        bot.reply_to(message, "❌ Uso:\n`/anuncio Tu mensaje aquí`", parse_mode="Markdown")
        return

    texto_anuncio = partes[1]

    if not os.path.exists(DATA_FILE):
        bot.reply_to(message, "⚠️ No hay usuarios registrados.")
        return

    enviados = 0
    errores = 0

    with open(DATA_FILE, "r") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) >= 1 and parts[0]:
                user_id = parts[0]
                try:
                    bot.send_message(user_id, f"📢 ANUNCIO:\n\n{texto_anuncio}")
                    enviados += 1
                except Exception:
                    errores += 1

    bot.reply_to(
        message,
        f"✅ Anuncio enviado.\n\n📤 Enviados: {enviados}\n❌ Errores: {errores}"
    )

# ===========================
# /eliminar (solo admins)
# ===========================
@bot.message_handler(commands=["eliminar"])
def eliminar_usuario(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "⛔ No tienes permiso para usar este comando.")
        return

    partes = message.text.split()

    if len(partes) != 2:
        bot.reply_to(
            message,
            "❌ Uso:\n/eliminar @usuario\n/eliminar 5504611412"
        )
        return

    objetivo = partes[1].replace("@", "")

    if not os.path.exists(DATA_FILE):
        bot.reply_to(message, "⚠️ No hay usuarios registrados aún.")
        return

    with open(DATA_FILE, "r") as f:
        lineas = f.readlines()

    nuevas_lineas = []
    eliminado = False
    target_uid = ""
    target_uname = ""

    for line in lineas:
        parts = line.strip().split(",")

        if len(parts) < 3:
            nuevas_lineas.append(line)
            continue

        uid, uname, _ = parts[0], parts[1], parts[2]

        if uid == objetivo or uname.lower() == objetivo.lower():
            eliminado = True
            target_uid = uid
            target_uname = uname
        else:
            nuevas_lineas.append(line)

    if eliminado:
        with open(DATA_FILE, "w") as f:
            f.writelines(nuevas_lineas)

        bot.send_message(
            message.chat.id,
            f"🗑️ **Usuario eliminado**\n\n"
            f"👤 **Usuario:** @{target_uname} (`{target_uid}`)",
            parse_mode="Markdown"
        )
    else:
        bot.send_message(
            message.chat.id,
            f"❌ Usuario o ID '{objetivo}' no encontrado."
        )
# ===========================
# /broadcast (solo admins)
# ===========================
@bot.message_handler(commands=["broadcast"])
def broadcast(message):

    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "⛔ No tienes permiso para usar este comando.")
        return

    bot.reply_to(message, "✍️ Escribe el mensaje que deseas enviar a TODOS los usuarios registrados:")
    bot.register_next_step_handler(message, enviar_broadcast)


def enviar_broadcast(message):

    texto = message.text

    if not os.path.exists(DATA_FILE):
        bot.reply_to(message, "⚠️ No hay usuarios registrados.")
        return

    enviados = 0
    errores = 0

    with open(DATA_FILE, "r") as f:
        for line in f:
            parts = line.strip().split(",")

            if len(parts) >= 1:
                user_id = parts[0]

                try:
                    bot.send_message(user_id, f"📢 MENSAJE DEL ADMIN\n\n{texto}")
                    enviados += 1
                except:
                    errores += 1

    bot.reply_to(
        message,
        f"✅ Mensaje enviado.\n\n📤 Enviados: {enviados}\n❌ Errores: {errores}"
    )

# ===========================
# /id
# ===========================
@bot.message_handler(commands=["id"])
def mostrar_id(message):

    user_id = message.from_user.id
    username = message.from_user.username or "SinUsername"

    bot.reply_to(
        message,
        f"🆔 Tu ID es:\n\n{user_id}\n\n👤 Usuario: @{username}"
    )

# ===========================
# 🟢 Iniciar el bot
# ===========================
print("🤖 Bot en marcha...")
bot.infinity_polling(skip_pending=True)
