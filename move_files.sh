#!/bin/bash
cd /workspaces/Pifo
cp -r PhoneInfoTool/* . 2>/dev/null
cp PhoneInfoTool/.replit . 2>/dev/null
cp PhoneInfoTool/.local . 2>/dev/null
rm -rf PhoneInfoTool
rm -f PhoneInfoTool.zip
rm -f "Old Version vs. New Version.pdf"
rm -f normalize.css
rm -f move_files.sh
echo "Done!"
