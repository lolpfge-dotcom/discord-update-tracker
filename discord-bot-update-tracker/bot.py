import discord
from discord.ext import commands
import json
import os
from datetime import datetime

intents = discord.Intents.default()
intents.message_content = True
intents.guild_messages = True
intents.dm_messages = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Configuration file for monitored channels
CONFIG_FILE = 'monitored_channels.json'

def load_config():
    """Load monitored channels configuration"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {"channels": {}, "output_channel": None}

def save_config(config):
    """Save monitored channels configuration"""
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

@bot.event
async def on_ready():
    """Bot startup event"""
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guild(s)')
    try:
        synced = await bot.tree.sync()
        print(f'Synced {len(synced)} command(s)')
    except Exception as e:
        print(f'Failed to sync commands: {e}')

@bot.event
async def on_message(message):
    """Listen for messages in monitored channels"""
    # Ignore bot's own messages
    if message.author == bot.user:
        return
    
    config = load_config()
    output_channel_id = config.get('output_channel')
    
    # Check if this message is from a monitored channel
    channel_key = f"{message.guild.id}-{message.channel.id}"
    
    if channel_key in config.get('channels', {}):
        # Get output channel
        try:
            output_channel = bot.get_channel(output_channel_id)
            if output_channel is None:
                print(f"Output channel {output_channel_id} not found")
                return
            
            embed = discord.Embed(
                title=f"Update from {message.guild.name}",
                description=message.content if message.content else "No content",
                color=discord.Color.blue(),
                timestamp=datetime.now()
            )
            embed.set_author(
                name=message.author.name,
                icon_url=message.author.avatar.url if message.author.avatar else None
            )
            embed.add_field(
                name="Source",
                value=f"[#{message.channel.name}]({message.jump_url})",
                inline=True
            )
            embed.set_footer(text=f"Server: {message.guild.name}")
            
            # Forward message with embeds if they exist
            if message.embeds:
                await output_channel.send(embed=embed)
                for emb in message.embeds:
                    await output_channel.send(embed=emb)
            else:
                await output_channel.send(embed=embed)
                
        except Exception as e:
            print(f"Error forwarding message: {e}")
    
    await bot.process_commands(message)

@bot.tree.command(name="set_output", description="Set the output channel for updates")
@discord.app_commands.describe(channel="The channel to send aggregated updates to")
async def set_output(interaction: discord.Interaction, channel: discord.TextChannel):
    """Set output channel for aggregated updates"""
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("You need administrator permissions!", ephemeral=True)
        return
    
    config = load_config()
    config['output_channel'] = channel.id
    save_config(config)
    
    await interaction.response.send_message(
        f"Output channel set to {channel.mention}",
        ephemeral=True
    )

@bot.tree.command(name="monitor_channel", description="Add a channel to monitor for updates")
@discord.app_commands.describe(
    server_id="Server ID to monitor",
    channel_id="Channel ID to monitor"
)
async def monitor_channel(interaction: discord.Interaction, server_id: int, channel_id: int):
    """Add a channel to monitor"""
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("You need administrator permissions!", ephemeral=True)
        return
    
    config = load_config()
    channel_key = f"{server_id}-{channel_id}"
    config['channels'][channel_key] = {
        'server_id': server_id,
        'channel_id': channel_id,
        'added_at': datetime.now().isoformat()
    }
    save_config(config)
    
    await interaction.response.send_message(
        f"Now monitoring channel {channel_id} from server {server_id}",
        ephemeral=True
    )

@bot.tree.command(name="unmonitor_channel", description="Stop monitoring a channel")
@discord.app_commands.describe(
    server_id="Server ID",
    channel_id="Channel ID to stop monitoring"
)
async def unmonitor_channel(interaction: discord.Interaction, server_id: int, channel_id: int):
    """Remove a channel from monitoring"""
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("You need administrator permissions!", ephemeral=True)
        return
    
    config = load_config()
    channel_key = f"{server_id}-{channel_id}"
    
    if channel_key in config['channels']:
        del config['channels'][channel_key]
        save_config(config)
        await interaction.response.send_message(
            f"Stopped monitoring channel {channel_id} from server {server_id}",
            ephemeral=True
        )
    else:
        await interaction.response.send_message(
            "Channel not found in monitoring list",
            ephemeral=True
        )

@bot.tree.command(name="list_monitored", description="List all monitored channels")
async def list_monitored(interaction: discord.Interaction):
    """List all monitored channels"""
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("You need administrator permissions!", ephemeral=True)
        return
    
    config = load_config()
    channels = config.get('channels', {})
    
    if not channels:
        await interaction.response.send_message("No channels being monitored", ephemeral=True)
        return
    
    message = "**Monitored Channels:**\n"
    for key, data in channels.items():
        message += f"- Server: {data['server_id']}, Channel: {data['channel_id']}\n"
    
    await interaction.response.send_message(message, ephemeral=True)

def main():
    """Start the bot"""
    token = os.getenv('DISCORD_BOT_TOKEN')
    if not token:
        raise ValueError("DISCORD_BOT_TOKEN environment variable not set")
    bot.run(token)

if __name__ == '__main__':
    main()
