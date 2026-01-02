#!/bin/bash
# setup.sh - Initial setup for Dark-WA on Replit

echo "🔧 Setting up Dark-WA on Replit..."

# Create necessary directories
mkdir -p public
mkdir -p templates
mkdir -p logs

# Install additional packages if needed
echo "Installing additional packages..."
apt-get update
apt-get install -y xfonts-base xfonts-75dpi xfonts-100dpi

# Set permissions
chmod +x main.py
chmod +x setup.sh

# Create symlink for novnc
ln -sf /usr/share/novnc public/novnc

echo "✅ Setup complete!"
echo "👉 Run 'python3 main.py' to start Dark-WA"