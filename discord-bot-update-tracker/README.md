# Discord Update Tracker Bot

A Discord bot that aggregates update messages from multiple servers into one central channel.

## Features

- Monitor specific channels from different Discord servers
- Aggregate all updates to a central channel
- Admin commands to manage monitored channels
- Embed-based message forwarding with source information

## Setup

### 1. Create a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application"
3. Go to "Bot" section and click "Add Bot"
4. Copy the token (this is your `DISCORD_BOT_TOKEN`)
5. Enable these intents:
   - Message Content Intent
   - Server Members Intent (optional)

### 2. Invite Bot to Your Server

1. Go to OAuth2 → URL Generator
2. Select scopes: `bot`
3. Select permissions:
   - Send Messages
   - Embed Links
   - Read Messages/View Channels
4. Use the generated URL to invite the bot

### 3. Deploy to Render

1. Create a new "Background Worker" on Render
2. Connect your GitHub repository (or use this project)
3. Set environment variable:
   - `DISCORD_BOT_TOKEN`: Your bot token from step 1
4. Deploy!

## Commands

All commands require Administrator permissions:

- `/set_output <channel>` - Set the output channel for aggregated updates
- `/monitor_channel <server_id> <channel_id>` - Add a channel to monitor
- `/unmonitor_channel <server_id> <channel_id>` - Stop monitoring a channel
- `/list_monitored` - View all monitored channels

## Getting Server/Channel IDs

1. Enable Developer Mode in Discord (User Settings → Advanced → Developer Mode)
2. Right-click on a server or channel
3. Click "Copy Server/Channel ID"

## How It Works

1. Bot listens to all messages in monitored channels
2. When a message is detected, it creates an embed with:
   - Original message content
   - Source server and channel
   - Author information
   - Link to original message
3. Forwards the embed to your output channel

## Example Usage

1. `/set_output #updates` - Set #updates as the output channel
2. `/monitor_channel 123456789 987654321` - Monitor a specific channel
3. Messages from that channel will now appear in #updates

## Support

For issues or questions, check the Discord Developer Portal documentation.
