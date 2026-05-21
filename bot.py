import discord
from discord.ext import commands
import json
import os
import random
from datetime import datetime
from dotenv import load_dotenv
from discord import app_commands

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

FREEAGENT_CHANNEL_ID = 1487520790487236769
RECOMMEND_CHANNEL_ID = 1506091986422337576
CONTRACT_LOGS_CHANNEL_ID = 1487832392176631978
CONTRACT_RESULTS_CHANNEL_ID = 1501967571413373058

PALMEIRAS_ROLE_ID = int(os.getenv("PALMEIRAS_ROLE_ID"))
FLAMENGO_ROLE_ID = int(os.getenv("FLAMENGO_ROLE_ID"))
RACING_ROLE_ID = int(os.getenv("RACING_ROLE_ID"))
ATLETICO_MINEIRO_ROLE_ID = int(os.getenv("ATLETICO_MINEIRO_ROLE_ID"))
GREMIO_ROLE_ID = int(os.getenv("GREMIO_ROLE_ID"))
PENAROL_ROLE_ID = int(os.getenv("PENAROL_ROLE_ID"))
PAYSANDU_ROLE_ID = int(os.getenv("PAYSANDU_ROLE_ID"))
CRUZEIRO_ROLE_ID = int(os.getenv("CRUZEIRO_ROLE_ID"))
CORINTHIANS_ROLE_ID = int(os.getenv("CORINTHIANS_ROLE_ID"))
BOCA_JUNIORS_ROLE_ID = int(os.getenv("BOCA_JUNIORS_ROLE_ID"))
RIVER_PLATE_ROLE_ID = int(os.getenv("RIVER_PLATE_ROLE_ID"))
SAO_PAULO_ROLE_ID = int(os.getenv("SAO_PAULO_ROLE_ID"))

TEAM_ROLE_IDS = [
    PALMEIRAS_ROLE_ID,
    FLAMENGO_ROLE_ID,
    RACING_ROLE_ID,
    ATLETICO_MINEIRO_ROLE_ID,
    GREMIO_ROLE_ID,
    PENAROL_ROLE_ID,
    PAYSANDU_ROLE_ID,
    CRUZEIRO_ROLE_ID,
    CORINTHIANS_ROLE_ID,
    BOCA_JUNIORS_ROLE_ID,
    RIVER_PLATE_ROLE_ID,
    SAO_PAULO_ROLE_ID
]

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

free_agency_open = True
user_recommend_count = {}
contracts_data = {}


def save_data():
    data = {
        "free_agency_open": free_agency_open,
        "user_recommend_count": user_recommend_count,
        "contracts_data": contracts_data
    }

    with open("rfo_simple_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_data():
    global free_agency_open
    global user_recommend_count
    global contracts_data

    if not os.path.exists("rfo_simple_data.json"):
        print("Arquivo de dados não encontrado.")
        return

    try:
        with open("rfo_simple_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)

        free_agency_open = data.get("free_agency_open", True)
        user_recommend_count = data.get("user_recommend_count", {})
        contracts_data = data.get("contracts_data", {})

        print("Dados carregados com sucesso.")

    except Exception as e:
        print(f"Erro ao carregar dados: {e}")


@bot.event
async def on_ready():
    load_data()
    await bot.tree.sync()
    print(f"Bot conectado como {bot.user}")


@app_commands.checks.has_role(123456789012345678)
@bot.tree.command(name="freeagent", description="Enviar seu free agent")
async def freeagent(
    interaction: discord.Interaction,
    position: str,
    experience: str
):
    if not free_agency_open:
        await interaction.response.send_message(
            "O free agency está fechado.",
            ephemeral=True
        )
        return

    channel = bot.get_channel(FREEAGENT_CHANNEL_ID)

    if channel is None:
        await interaction.response.send_message(
            "Canal de free agents não encontrado.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title="Free Agent",
        color=0x2b2d31
    )

    embed.set_author(
        name=interaction.user.name,
        icon_url=interaction.user.display_avatar.url
    )

    embed.add_field(
        name="Position",
        value=position,
        inline=True
    )

    embed.add_field(
        name="Experience",
        value=experience,
        inline=True
    )

    embed.add_field(
        name="Player",
        value=interaction.user.mention,
        inline=False
    )

    embed.set_footer(
        text=f"VAS Contract System • {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    )

    await channel.send(embed=embed)

    await interaction.response.send_message(
        "Free agent enviado com sucesso.",
        ephemeral=True
    )


@bot.tree.command(name="recommend", description="Recomendar um jogador")
async def recommend(interaction: discord.Interaction, user: discord.Member):
    channel = bot.get_channel(RECOMMEND_CHANNEL_ID)

    if channel is None:
        await interaction.response.send_message(
            "Canal de recomendações não encontrado.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title="Recommend Alert!",
        description=f"{user.mention} foi recomendado por {interaction.user.mention}",
        color=0xF1C40F
    )

    embed.set_thumbnail(url=user.display_avatar.url)

    await channel.send(embed=embed)

    await interaction.response.send_message(
        "Recomendação enviada.",
        ephemeral=True
    )


@app_commands.checks.has_role(1487211404015570974)
@bot.tree.command(name="contract", description="Propor um contrato")
async def contract(
    interaction: discord.Interaction,
    player: discord.Member,
    team: str,
    position: str,
    role: str
):
    contract_id = str(random.randint(1000000000000, 9999999999999))

    embed = discord.Embed(
        title="Agreement Contract",
        description="By signing this contract, you commit to representing the Contractor.",
        color=0x3498db
    )

    embed.add_field(name="Signee", value=player.mention, inline=True)
    embed.add_field(name="Contractor", value=interaction.user.mention, inline=True)
    embed.add_field(name="Contract ID", value=contract_id, inline=True)
    embed.add_field(name="Team", value=team, inline=True)
    embed.add_field(name="Position", value=position, inline=True)
    embed.add_field(name="Role", value=role, inline=True)

    embed.set_footer(
        text=f"VAS Contract System • {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    )

    view = ContractView(
        contract_id,
        player,
        interaction.user,
        team,
        position,
        role
    )

    try:
        await player.send(embed=embed, view=view)

        await interaction.response.send_message(
            f"Proposta enviada para {player.mention} no privado.",
            ephemeral=True
        )

    except discord.Forbidden:
        await interaction.response.send_message(
            "Não foi possível enviar a DM para este jogador.",
            ephemeral=True
        )


class ContractView(discord.ui.View):
    def __init__(self, contract_id, player, contractor, team, position, role):
        super().__init__(timeout=None)

        self.contract_id = contract_id
        self.player = player
        self.contractor = contractor
        self.team = team
        self.position = position
        self.role = role

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.green)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.player.id:
            await interaction.response.send_message(
                "Apenas o jogador destinatário pode aceitar.",
                ephemeral=True
            )
            return

        manager_team_role = None

        for role in self.contractor.roles:
            if role.id in TEAM_ROLE_IDS:
                manager_team_role = role
                break

        if manager_team_role is None:
            await interaction.response.send_message(
                "O manager não possui um cargo válido.",
                ephemeral=True
            )
            return

        await self.player.add_roles(manager_team_role)

        contracts_data[str(self.player.id)] = {
            "contract_id": self.contract_id,
            "team": self.team,
            "position": self.position,
            "role": self.role,
            "contractor": str(self.contractor.id)
        }

        save_data()

        embed = discord.Embed(
            title="Agreement Contract",
            color=0x2ecc71
        )

        embed.description = (
            f"Contract **{self.contract_id}** has been accepted by "
            f"{self.player.mention}."
        )

        embed.add_field(name="Signee", value=self.player.mention, inline=True)
        embed.add_field(name="Contractor", value=self.contractor.mention, inline=True)
        embed.add_field(name="Contract ID", value=self.contract_id, inline=True)
        embed.add_field(name="Team", value=self.team, inline=True)
        embed.add_field(name="Position", value=self.position, inline=True)
        embed.add_field(name="Role", value=self.role, inline=True)

        await interaction.response.edit_message(
            content=f"{self.player.mention} has been signed to **{self.team}**.",
            embed=embed,
            view=None
        )

        logs = bot.get_channel(CONTRACT_LOGS_CHANNEL_ID)
        results_channel = bot.get_channel(CONTRACT_RESULTS_CHANNEL_ID)

        if results_channel:
            accepted_embed = discord.Embed(
                title="Contract Accepted",
                color=0x2ecc71
            )

            accepted_embed.add_field(
                name="Player",
                value=self.player.mention,
                inline=True
            )

            accepted_embed.add_field(
                name="Manager",
                value=self.contractor.mention,
                inline=True
            )

            accepted_embed.add_field(
                name="Team",
                value=self.team,
                inline=True
            )

            accepted_embed.add_field(
                name="Position",
                value=self.position,
                inline=True
            )

            accepted_embed.add_field(
                name="Role",
                value=self.role,
                inline=True
            )

            accepted_embed.add_field(
                name="Contract ID",
                value=self.contract_id,
                inline=True
            )

            accepted_embed.set_footer(
                text=f"VAS Contract System • {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            )

            await results_channel.send(embed=accepted_embed)

        if logs:
            await logs.send(
                f"{self.player.mention} accepted a offer from "
                f"{self.team} by {self.contractor.mention}"
            )

    @discord.ui.button(label="Reject", style=discord.ButtonStyle.red)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.player.id:
            await interaction.response.send_message(
                "Apenas o jogador destinatário pode rejeitar.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Agreement Contract",
            color=0xe74c3c
        )

        embed.description = (
            f"Contract **{self.contract_id}** has been declined by "
            f"{self.player.mention}."
        )

        embed.add_field(name="Signee", value=self.player.mention, inline=True)
        embed.add_field(name="Contractor", value=self.contractor.mention, inline=True)
        embed.add_field(name="Contract ID", value=self.contract_id, inline=True)
        embed.add_field(name="Team", value=self.team, inline=True)
        embed.add_field(name="Position", value=self.position, inline=True)
        embed.add_field(name="Role", value=self.role, inline=True)

        await interaction.response.edit_message(
            content=f"{self.player.mention} rejected the contract from **{self.team}**.",
            embed=embed,
            view=None
        )

        results_channel = bot.get_channel(CONTRACT_RESULTS_CHANNEL_ID)

        if results_channel:
            rejected_embed = discord.Embed(
                title="Contract Rejected",
                color=0xe74c3c
            )

            rejected_embed.add_field(
                name="Player",
                value=self.player.mention,
                inline=True
            )

            rejected_embed.add_field(
                name="Manager",
                value=self.contractor.mention,
                inline=True
            )

            rejected_embed.add_field(
                name="Team",
                value=self.team,
                inline=True
            )

            rejected_embed.add_field(
                name="Position",
                value=self.position,
                inline=True
            )

            rejected_embed.add_field(
                name="Role",
                value=self.role,
                inline=True
            )

            rejected_embed.add_field(
                name="Contract ID",
                value=self.contract_id,
                inline=True
            )

            rejected_embed.set_footer(
                text=f"VAS Contract System • {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            )

            await results_channel.send(embed=rejected_embed)


@bot.tree.error
async def on_app_command_error(
    interaction: discord.Interaction,
    error: app_commands.AppCommandError
):
    if isinstance(error, app_commands.errors.MissingRole):
        await interaction.response.send_message(
            "Você não possui permissão para usar este comando.",
            ephemeral=True
        )

    elif isinstance(error, app_commands.errors.MissingAnyRole):
        await interaction.response.send_message(
            "Você não possui os cargos necessários.",
            ephemeral=True
        )

    else:
        print(error)

bot.run(TOKEN)