#!/usr/bin/env python3

import asyncio
import os
import sys
from typing import Any

from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from navidrome_mcp.bin.navidrome_client import NavidromeClient

# Configuration depuis variables d'environnement
load_dotenv()
NAVIDROME_URL = os.getenv("NAVIDROME_URL", "http://localhost:4533")
NAVIDROME_USER = os.getenv("NAVIDROME_USER", "")
NAVIDROME_PASSWORD = os.getenv("NAVIDROME_PASSWORD", "")

if not NAVIDROME_USER or not NAVIDROME_PASSWORD:
    print(
        "❌ NAVIDROME_USER et NAVIDROME_PASSWORD doivent être définis", file=sys.stderr
    )
    sys.exit(1)

# Initialisation du client Navidrome
client = NavidromeClient(NAVIDROME_URL, NAVIDROME_USER, NAVIDROME_PASSWORD)

# Création du serveur MCP
server = Server("navidrome-mcp")

# Définition des outils
TOOLS = [
    Tool(
        name="search_songs",
        description="Recherche des morceaux dans la bibliothèque musicale par titre"
        ", artiste ou album",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Terme de recherche (titre, artiste, album)",
                },
                "count": {
                    "type": "number",
                    "description": "Nombre maximum de résultats (défaut: 20)",
                    "default": 20,
                },
            },
            "required": ["query"],
        },
    ),
    Tool(
        name="get_playlists",
        description="Liste toutes les playlists disponibles",
        inputSchema={
            "type": "object",
            "properties": {},
        },
    ),
    Tool(
        name="get_playlist",
        description="Récupère le détail d'une playlist spécifique avec ses morceaux",
        inputSchema={
            "type": "object",
            "properties": {
                "id": {
                    "type": "string",
                    "description": "ID de la playlist",
                },
            },
            "required": ["id"],
        },
    ),
    Tool(
        name="create_playlist",
        description="Crée une nouvelle playlist avec optionnellement des morceaux",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Nom de la playlist",
                },
                "song_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Liste optionnelle d'IDs de morceaux à ajouter",
                    "default": [],
                },
            },
            "required": ["name"],
        },
    ),
    Tool(
        name="add_to_playlist",
        description="Ajoute des morceaux à une playlist existante",
        inputSchema={
            "type": "object",
            "properties": {
                "playlist_id": {
                    "type": "string",
                    "description": "ID de la playlist",
                },
                "song_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Liste d'IDs de morceaux à ajouter",
                },
            },
            "required": ["playlist_id", "song_ids"],
        },
    ),
    Tool(
        name="get_album",
        description="Récupère les détails d'un album avec ses morceaux",
        inputSchema={
            "type": "object",
            "properties": {
                "id": {
                    "type": "string",
                    "description": "ID de l'album",
                },
            },
            "required": ["id"],
        },
    ),
    Tool(
        name="get_random_songs",
        description="Récupère des morceaux aléatoires, optionnellement filtrés par"
        " genre",
        inputSchema={
            "type": "object",
            "properties": {
                "count": {
                    "type": "number",
                    "description": "Nombre de morceaux à récupérer (défaut: 10)",
                    "default": 10,
                },
                "genre": {
                    "type": "string",
                    "description": "Genre musical pour filtrer (optionnel)",
                },
            },
        },
    ),
    Tool(
        name="get_genres",
        description="Liste tous les genres musicaux disponibles dans la bibliothèque",
        inputSchema={
            "type": "object",
            "properties": {},
        },
    ),
]


@server.list_tools()  # type: ignore
async def list_tools() -> list[Tool]:
    """Liste tous les outils disponibles"""
    return TOOLS


@server.call_tool()  # type: ignore
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Gestion des appels d'outils"""
    try:
        if name == "search_songs":
            query = arguments["query"]
            count = arguments.get("count", 20)
            result = await client.search_songs(query, count)

        elif name == "get_playlists":
            result = await client.get_playlists()

        elif name == "get_playlist":
            playlist_id = arguments["id"]
            result = await client.get_playlist(playlist_id)

        elif name == "create_playlist":
            name_playlist = arguments["name"]
            song_ids = arguments.get("song_ids", [])
            result = await client.create_playlist(name_playlist, song_ids)

        elif name == "add_to_playlist":
            playlist_id = arguments["playlist_id"]
            song_ids = arguments["song_ids"]
            result = await client.add_to_playlist(playlist_id, song_ids)

        elif name == "get_album":
            album_id = arguments["id"]
            result = await client.get_album(album_id)

        elif name == "get_random_songs":
            count = arguments.get("count", 10)
            genre = arguments.get("genre")
            result = await client.get_random_songs(count, genre)

        elif name == "get_genres":
            result = await client.get_genres()

        else:
            raise ValueError(f"Outil inconnu: {name}")

        import json

        return [
            TextContent(
                type="text", text=json.dumps(result, indent=2, ensure_ascii=False)
            )
        ]

    except Exception as e:
        return [TextContent(type="text", text=f"Erreur: {str(e)}")]


async def main() -> None:
    """Point d'entrée principal"""
    async with stdio_server() as (read_stream, write_stream):
        print("🎵 Navidrome MCP Server démarré", file=sys.stderr)
        await server.run(
            read_stream, write_stream, server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
