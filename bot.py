import os, discord, aiohttp
from dotenv import load_dotenv
from discord import app_commands
from discord.ui import View, Button
load_dotenv()

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

#commands    
#Mee6 leaderboard command + API (/top)
class LeaderboardView(View):
    def __init__(self, pages: list, interaction: discord.Interaction):
        super().__init__(timeout=300)
        self.pages = pages
        self.current = 0
        self.interaction = interaction

    def build_embed(self) -> discord.Embed:
        start = self.current * 10 + 1
        lines = []
        for i, p in enumerate(self.pages[self.current], start):
            lines.append(f"**#{i}** {p['username']}#{p['discriminator']} — Level {p['level']} ({p['xp']} XP)")
        return discord.Embed(
            title=f"🏆 Level Leaderboard — Page {self.current + 1}/{len(self.pages)}",
            description="\n".join(lines),
            color=discord.Color.gold()
        )

    async def update(self):
        for child in self.children:
            child.disabled = False
        if self.current == 0:
            self.children[0].disabled = True
        if self.current == len(self.pages) - 1:
            self.children[1].disabled = True
        await self.interaction.followup.edit(original_message=None, embed=self.build_embed(), view=self)

    @discord.ui.button(label="⬅️ Prev", style=discord.ButtonStyle.secondary)
    async def prev(self, interaction, _):
        if self.current > 0:
            self.current -= 1
            await interaction.response.edit_message(embed=self.build_embed(), view=self)

    @discord.ui.button(label="➡️ Next", style=discord.ButtonStyle.secondary)
    async def nxt(self, interaction, _):
        if self.current < len(self.pages) - 1:
            self.current += 1
            await interaction.response.edit_message(embed=self.build_embed(), view=self)



#Help command (/help)
@tree.command(name="plshelp", description="Display list of commands")
async def help_cmd(interaction: discord.Interaction):
    embed = discord.Embed(title="Commands")
    for cmd in tree.get_commands():
        embed.add_field(name=f"/{cmd.name}", value=(cmd.description or "No description") + ("\n" * 2), inline=False)
    try:
        await interaction.user.send(embed=embed)
        await interaction.response.send_message("Check your DMs!", ephemeral=True)
    except discord.Forbidden:
        await interaction.response.send_message("Could not DM you.", ephemeral=True)   

        

@tree.command(name="top", description="Shows Mee6 Leaderboard")
async def top(interaction: discord.Interaction):
    await interaction.response.defer()

    guild_id = interaction.guild.id
    url = f"https://mee6.xyz/api/plugins/levels/leaderboard/{guild_id}?limit=1000"

    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status != 200:
                await interaction.followup.send("Could not fetch leaderboard")
                return
            data = await resp.json()

    players = data["players"]
    page_size = 10
    pages = [players[i:i + page_size] for i in range(0, len(players), page_size)]

    view = LeaderboardView(pages, interaction)
    await interaction.followup.send(embed=view.build_embed(), view=view)



# # #Show danii's sensitivity (/sens)
# @tree.command(name="sens", description="Show danii's sensitivity")
# async def sens(interaction: discord.Interaction):
#     await interaction.response.send_message(f"Danii's Apex Legends sensitivity is 2.1 @ 1600dpi")



@client.event
async def on_ready():
    tree.copy_global_to(guild=discord.Object(id=(os.getenv("GUILD_ID"))))
    await tree.sync(guild=discord.Object(id=(os.getenv("GUILD_ID"))))
    print(f"Synced {len(tree.get_commands())} slash commands to guild")

client.run(os.getenv("DISCORD_TOKEN"))

