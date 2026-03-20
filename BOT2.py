import discord
from discord.ext import commands
import asyncio

# ─────────────────────────────────────────
#  KONFIGURACJA
# ─────────────────────────────────────────
import os
TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = "-"
# ─────────────────────────────────────────

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# ══════════════════════════════════════════
#  START
# ══════════════════════════════════════════

@bot.event
async def on_ready():
    print(f"✅ Zalogowano jako {bot.user}")
    print(f"   Prefix: {PREFIX}")
    await bot.change_presence(activity=discord.Activity(
        type=discord.ActivityType.watching,
        name=f"{PREFIX}help"
    ))

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Nie masz uprawnień do tej komendy.")
    elif isinstance(error, commands.BotMissingPermissions):
        await ctx.send("❌ Bot nie ma wymaganych uprawnień.")
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("❌ Nie znaleziono użytkownika.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Brakuje argumentu! Użyj: `{PREFIX}help {ctx.command}`")
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        await ctx.send(f"❌ Błąd: {error}")

# ══════════════════════════════════════════
#  PING
# ══════════════════════════════════════════

@bot.command(name="ping")
async def ping(ctx):
    """Sprawdza opóźnienie bota."""
    ms = round(bot.latency * 1000)
    kolor = discord.Color.green() if ms < 100 else discord.Color.orange()
    embed = discord.Embed(title="🏓 Pong!", description=f"Opóźnienie: **{ms} ms**", color=kolor)
    await ctx.send(embed=embed)

# ══════════════════════════════════════════
#  PURGE
# ══════════════════════════════════════════

@bot.command(name="purge")
@commands.has_permissions(manage_messages=True)
async def purge(ctx, ilosc: int):
    """Usuwa podaną liczbę wiadomości.
    Użycie: -purge 10
    """
    if ilosc < 1 or ilosc > 500:
        await ctx.send("❌ Podaj liczbę od 1 do 500.")
        return

    usuniete = await ctx.channel.purge(limit=ilosc + 1)
    ilosc_usunieta = len(usuniete) - 1

    embed = discord.Embed(
        title="🗑️ Wiadomości usunięte",
        description=f"Usunięto **{ilosc_usunieta}** wiadomości.",
        color=discord.Color.red()
    )
    potwierdzenie = await ctx.send(embed=embed)
    await asyncio.sleep(3)
    await potwierdzenie.delete()

# ══════════════════════════════════════════
#  MUTE
# ══════════════════════════════════════════

@bot.command(name="mute")
@commands.has_permissions(moderate_members=True)
async def mute(ctx, member: discord.Member, minuty: int = 10, *, powod: str = "Brak powodu"):
    """Wycisza użytkownika na X minut.
    Użycie: -mute @user 30 spam
    """
    if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        await ctx.send("❌ Nie możesz wyciszyć osoby z równą lub wyższą rolą.")
        return

    if minuty < 1 or minuty > 40320:
        await ctx.send("❌ Czas musi być od 1 do 40320 minut (28 dni).")
        return

    czas = discord.utils.utcnow() + discord.timedelta(minutes=minuty)
    await member.timeout(czas, reason=powod)

    embed = discord.Embed(title="🔇 Użytkownik wyciszony", color=discord.Color.orange())
    embed.add_field(name="Użytkownik", value=member.mention, inline=True)
    embed.add_field(name="Czas", value=f"{minuty} minut", inline=True)
    embed.add_field(name="Powód", value=powod, inline=False)
    embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)

    try:
        dm = discord.Embed(
            title=f"🔇 Zostałeś wyciszony na {ctx.guild.name}",
            description=f"**Czas:** {minuty} minut\n**Powód:** {powod}",
            color=discord.Color.orange()
        )
        await member.send(embed=dm)
    except discord.Forbidden:
        pass

# ══════════════════════════════════════════
#  UNMUTE
# ══════════════════════════════════════════

@bot.command(name="unmute")
@commands.has_permissions(moderate_members=True)
async def unmute(ctx, member: discord.Member):
    """Odcisza użytkownika.
    Użycie: -unmute @user
    """
    await member.timeout(None)

    embed = discord.Embed(
        title="🔊 Użytkownik odciszony",
        description=f"{member.mention} został odciszony.",
        color=discord.Color.green()
    )
    embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)

# ══════════════════════════════════════════
#  KICK
# ══════════════════════════════════════════

@bot.command(name="kick")
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, powod: str = "Brak powodu"):
    """Wyrzuca użytkownika z serwera.
    Użycie: -kick @user powód
    """
    if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        await ctx.send("❌ Nie możesz wyrzucić osoby z równą lub wyższą rolą.")
        return

    try:
        dm = discord.Embed(
            title=f"👢 Zostałeś wyrzucony z {ctx.guild.name}",
            description=f"**Powód:** {powod}",
            color=discord.Color.red()
        )
        await member.send(embed=dm)
    except discord.Forbidden:
        pass

    await member.kick(reason=powod)

    embed = discord.Embed(title="👢 Użytkownik wyrzucony", color=discord.Color.red())
    embed.add_field(name="Użytkownik", value=f"{member} ({member.id})", inline=True)
    embed.add_field(name="Powód", value=powod, inline=False)
    embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)

# ══════════════════════════════════════════
#  BAN
# ══════════════════════════════════════════

@bot.command(name="ban")
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, powod: str = "Brak powodu"):
    """Banuje użytkownika.
    Użycie: -ban @user powód
    """
    if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        await ctx.send("❌ Nie możesz zbanować osoby z równą lub wyższą rolą.")
        return

    try:
        dm = discord.Embed(
            title=f"🔨 Zostałeś zbanowany na {ctx.guild.name}",
            description=f"**Powód:** {powod}",
            color=discord.Color.dark_red()
        )
        await member.send(embed=dm)
    except discord.Forbidden:
        pass

    await member.ban(reason=powod, delete_message_days=0)

    embed = discord.Embed(title="🔨 Użytkownik zbanowany", color=discord.Color.dark_red())
    embed.add_field(name="Użytkownik", value=f"{member} ({member.id})", inline=True)
    embed.add_field(name="Powód", value=powod, inline=False)
    embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)

# ══════════════════════════════════════════
#  UNBAN
# ══════════════════════════════════════════

@bot.command(name="unban")
@commands.has_permissions(ban_members=True)
async def unban(ctx, user_id: int, *, powod: str = "Brak powodu"):
    """Odbanowuje użytkownika po ID.
    Użycie: -unban 123456789
    """
    try:
        user = await bot.fetch_user(user_id)
        await ctx.guild.unban(user, reason=powod)

        embed = discord.Embed(title="✅ Użytkownik odbanowany", color=discord.Color.green())
        embed.add_field(name="Użytkownik", value=f"{user} ({user.id})", inline=True)
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
        await ctx.send(embed=embed)
    except discord.NotFound:
        await ctx.send("❌ Nie znaleziono bana dla tego ID.")

# ══════════════════════════════════════════
#  WARN
# ══════════════════════════════════════════

ostrzezenia = {}

@bot.command(name="warn")
@commands.has_permissions(manage_messages=True)
async def warn(ctx, member: discord.Member, *, powod: str = "Brak powodu"):
    """Ostrzega użytkownika.
    Użycie: -warn @user powód
    """
    uid = str(member.id)
    if uid not in ostrzezenia:
        ostrzezenia[uid] = []
    ostrzezenia[uid].append(powod)
    ilosc = len(ostrzezenia[uid])

    embed = discord.Embed(title="⚠️ Ostrzeżenie", color=discord.Color.yellow())
    embed.add_field(name="Użytkownik", value=member.mention, inline=True)
    embed.add_field(name="Ostrzeżenie nr", value=f"#{ilosc}", inline=True)
    embed.add_field(name="Powód", value=powod, inline=False)
    embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)

    try:
        dm = discord.Embed(
            title=f"⚠️ Otrzymałeś ostrzeżenie na {ctx.guild.name}",
            description=f"**Powód:** {powod}\n**Łącznie ostrzeżeń:** {ilosc}",
            color=discord.Color.yellow()
        )
        await member.send(embed=dm)
    except discord.Forbidden:
        pass

@bot.command(name="warnings")
async def warnings(ctx, member: discord.Member):
    """Pokazuje ostrzeżenia użytkownika.
    Użycie: -warnings @user
    """
    uid = str(member.id)
    lista = ostrzezenia.get(uid, [])

    if not lista:
        await ctx.send(f"✅ {member.mention} nie ma żadnych ostrzeżeń.")
        return

    embed = discord.Embed(title=f"⚠️ Ostrzeżenia — {member}", color=discord.Color.yellow())
    for i, w in enumerate(lista, 1):
        embed.add_field(name=f"#{i}", value=w, inline=False)
    await ctx.send(embed=embed)

# ══════════════════════════════════════════
#  URUCHOMIENIE
# ══════════════════════════════════════════

bot.run(TOKEN)
