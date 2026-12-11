import os, discord, aiohttp
from dotenv import load_dotenv
from discord import app_commands
load_dotenv()

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

#commands
#Mee6 leaderboard command + API (/top)
@tree.command(name="top", description="Shows Mee6 Leaderboard")
async def top(interaction: discord.Interaction):
    await interaction.response.defer() # Thinking while fetching leaderboard
    
    guild_id = interaction.guild.id
    url = f"https://mee6.xyz/api/plugins/levels/leaderboard/{guild_id}"

    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status != 200:
                await interaction.followup.send("Could not fetch leaderboard")
                return
            data = await resp.json()

    players = data["players"][:10] # top 10 
    lines = []
    for i, p in enumerate(players, 1):
        lines.append(f"**#{i}** {p['username']}#{p['discriminator']} — Level {p['level']} ({p['xp']} XP)")

    embed = discord.Embed(title="🏆 Level Leaderboard", description="\n".join(lines), color=discord.Color.gold())
    await interaction.followup.send(embed=embed)

#Show danii's sensitivity (/sens)
@tree.command(name="sens", description="Show danii's sensitivity")
async def sens(interaction: discord.Interaction):
    await interaction.response.send_message(f"Danii's sensitivity is 2.1 @ 1600dpi {round(client.latency * 1000)}ms")

@client.event
async def on_ready():
    await tree.sync()
    print(f"Synced {len(tree.get_commands())} slash commands")

client.run(os.getenv("DISCORD_TOKEN"))

