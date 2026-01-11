import discord
from discord.ext import commands
from discord import app_commands
import asyncio
import os
from dotenv import load_dotenv

# 1. Setup & Security
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
IMAGE_URL = "https://i.ibb.co/ccvJpJgR/IMG-20230417-WA0005.jpg"

# 2. Bot Configuration
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Dictionary to keep track of running loops per channel
active_tasks = {}

@bot.event
async def on_ready():
    # Syncs slash commands with Discord
    await bot.tree.sync()
    print(f'Logged in as {bot.user} and commands synced!')

# --- THE STOP COMMAND ---
@bot.tree.command(name="stop", description="Stops the photo spam in this channel")
async def stop(interaction: discord.Interaction):
    channel_id = interaction.channel_id
    
    if channel_id in active_tasks:
        active_tasks[channel_id].cancel() # Kills the loop
        del active_tasks[channel_id] # Clears the record
        await interaction.response.send_message("🛑 Spam stopped.")
    else:
        await interaction.response.send_message("No active spam found in this channel.", ephemeral=True)

# --- THE MENTION LOGIC ---
async def send_images(message):
    try:
        for i in range(100):
            await message.channel.send(IMAGE_URL)
            await asyncio.sleep(1.5) # Safer delay for hosting
    except asyncio.CancelledError:
        # This happens when /stop is called
        pass 

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if bot.user in message.mentions:
        channel_id = message.channel.id
        
        # Prevent double-starting in the same channel
        if channel_id in active_tasks:
            return await message.channel.send("Already sending photos! Use `/stop` first.")

        # Start the loop as a "Task" so we can track and cancel it
        task = asyncio.create_task(send_images(message))
        active_tasks[channel_id] = task
        
        # Clean up the dictionary once the task finishes naturally
        try:
            await task
        finally:
            if channel_id in active_tasks:
                del active_tasks[channel_id]

# Run the bot
bot.run(TOKEN)
