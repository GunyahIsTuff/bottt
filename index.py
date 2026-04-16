import discord
from discord import app_commands
import requests
import json
import os

DISCORD_TOKEN = "YOUR_DISCORD_BOT_TOKEN"
API_BASE = "http://localhost:5000"  # change if hosted

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

TOKEN_FILE = "tokens.json"

def load_tokens():
    if not os.path.exists(TOKEN_FILE):
        return {}
    with open(TOKEN_FILE, "r") as f:
        return json.load(f)

def save_tokens(tokens):
    with open(TOKEN_FILE, "w") as f:
        json.dump(tokens, f, indent=4)

user_tokens = load_tokens()

@client.event
async def on_ready():
    await tree.sync()
    print(f"Logged in as {client.user}")

# -------------------------
# /login (NEW)
# -------------------------
@tree.command(name="login", description="Login with a username")
@app_commands.describe(username="Your in-game username")
async def login_command(interaction: discord.Interaction, username: str):
    try:
        res = requests.get(
            f"{API_BASE}/v2/account/authenticate/custom",
            params={"username": username}
        )

        if res.status_code != 200:
            return await interaction.response.send_message(
                f"❌ Login failed ({res.status_code})\n```{res.text}```",
                ephemeral=True
            )

        data = res.json()

        if "token" not in data:
            return await interaction.response.send_message(
                "❌ No token returned.",
                ephemeral=True
            )

        token = data["token"]

        # store token
        user_tokens[str(interaction.user.id)] = token
        save_tokens(user_tokens)

        await interaction.response.send_message(
            f"✅ Logged in as **{username}**",
            ephemeral=True
        )

    except Exception as e:
        await interaction.response.send_message(
            f"❌ {str(e)}",
            ephemeral=True
        )

# -------------------------
# /account
# -------------------------
@tree.command(name="account", description="Get full account info")
async def account_command(interaction: discord.Interaction):
    user_id = str(interaction.user.id)

    if user_id not in user_tokens:
        return await interaction.response.send_message(
            "❌ Use /login first.",
            ephemeral=True
        )

    headers = {
        "Authorization": f"Bearer {user_tokens[user_id]}"
    }

    try:
        res = requests.get(f"{API_BASE}/v2/account", headers=headers)

        if res.status_code != 200:
            return await interaction.response.send_message(
                f"❌ Error {res.status_code}",
                ephemeral=True
            )

        data = res.json()

        await interaction.response.send_message(
            f"```json\n{json.dumps(data, indent=2)}\n```",
            ephemeral=True
        )

    except Exception as e:
        await interaction.response.send_message(
            f"❌ {str(e)}",
            ephemeral=True
        )

# -------------------------
# /credits
# -------------------------
@tree.command(name="credits", description="View your credits")
async def credits_command(interaction: discord.Interaction):
    user_id = str(interaction.user.id)

    if user_id not in user_tokens:
        return await interaction.response.send_message(
            "❌ Use /login first.",
            ephemeral=True
        )

    headers = {
        "Authorization": f"Bearer {user_tokens[user_id]}"
    }

    try:
        res = requests.get(f"{API_BASE}/v2/account", headers=headers)

        if res.status_code != 200:
            return await interaction.response.send_message(
                f"❌ Error {res.status_code}",
                ephemeral=True
            )

        data = res.json()
        wallet = data.get("wallet", {})

        embed = discord.Embed(
            title="💰 Your Credits",
            color=0x00ff99
        )
        embed.add_field(
            name="Soft Currency",
            value=f"{wallet.get('softCurrency', 0):,}",
            inline=False
        )
        embed.add_field(
            name="Hard Currency",
            value=f"{wallet.get('hardCurrency', 0):,}",
            inline=False
        )
        embed.add_field(
            name="Research Points",
            value=f"{wallet.get('researchPoints', 0):,}",
            inline=False
        )

        await interaction.response.send_message(embed=embed, ephemeral=True)

    except Exception as e:
        await interaction.response.send_message(
            f"❌ {str(e)}",
            ephemeral=True
        )

client.run(DISCORD_TOKEN)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
