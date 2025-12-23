import hashlib
import secrets
from typing import Any
from urllib.parse import urlencode

import httpx
from beartype import beartype


class NavidromeClient:
    """Client pour l'API Subsonic de Navidrome"""

    def __init__(self, base_url: str, username: str, password: str):
        """Instanciation d'un objet NavidromeClient

        :param base_url: URL de base de l'instance Navidrome
        :type base_url: str
        :param username: Nom d'utilisateur
        :type username: str
        :param password: Mot de passe
        :type password: str
        """
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.password = password
        self.client = httpx.AsyncClient(timeout=30.0)

    def _generate_auth(self) -> dict[str, str]:
        """Génère les paramètres d'authentification Subsonic

        :return: Salt et token d'authentification
        :rtype: dict[str, str]
        """
        salt = secrets.token_hex(16)
        token = hashlib.md5((self.password + salt).encode()).hexdigest()
        return {"salt": salt, "token": token}

    async def _request(
        self, endpoint: str, params: dict[str, Any] | None = None
    ) -> Any:
        """Effectue une requête à l'API Navidrome

        :param endpoint: Endpoint de l'API
        :type endpoint: str
        :param params: Paramètres supplémentaires, defaults to None
        :type params: dict | None, optional
        :raises Exception: Erreur réseau ou serveur
        :raises Exception: Erreur de réponse de l'API
        :return: Réponse Subsonic de l'API
        :rtype: dict
        """
        if params is None:
            params = {}
        auth = self._generate_auth()
        query_params = {
            "u": self.username,
            "t": auth["token"],
            "s": auth["salt"],
            "c": "navidrome-mcp",
            "f": "json",
            "v": "1.16.1",
            **params,
        }
        url = f"{self.base_url}/rest/{endpoint}?{urlencode(query_params, doseq=True)}"
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            data = response.json()
            subsonic_response = data.get("subsonic-response", {})
            if subsonic_response.get("status") == "failed":
                error_msg = subsonic_response.get("error", {}).get(
                    "message", "Requête échouée"
                )
                raise Exception(f"Erreur Navidrome: {error_msg}")
            return subsonic_response
        except httpx.HTTPError as e:
            raise Exception(f"Erreur HTTP: {str(e)}") from e

    @beartype
    async def search_songs(self, query: str, count: int = 20) -> Any:
        """Recherche des morceaux

        :param query: Requête de recherche
        :type query: str
        :param count: Nombre de morceaux à retourner, defaults to 20
        :type count: int, optional
        :return: Liste des morceaux trouvés
        :rtype: list[dict]
        """
        result = await self._request("search3", {"query": query, "songCount": count})
        return result.get("searchResult3", {}).get("song", [])

    @beartype
    async def get_playlists(self) -> Any:
        """Liste toutes les playlists"""
        result = await self._request("getPlaylists")
        return result.get("playlists", {}).get("playlist", [])

    @beartype
    async def get_playlist(self, playlist_id: str) -> Any:
        """Récupère une playlist spécifique"""
        result = await self._request("getPlaylist", {"id": playlist_id})
        return result.get("playlist", {})

    @beartype
    async def create_playlist(
        self, name: str, song_ids: list[str] | None = None
    ) -> Any:
        """Crée une nouvelle playlist"""
        params: dict[str, Any] = {"name": name}
        if song_ids:
            params["songId"] = song_ids

        result = await self._request("createPlaylist", params)
        return result.get("playlist", {})

    @beartype
    async def add_to_playlist(self, playlist_id: str, song_ids: list[str]) -> Any:
        """Ajoute des morceaux à une playlist"""
        await self._request(
            "updatePlaylist", {"playlistId": playlist_id, "songIdToAdd": song_ids}
        )
        return {"success": True}

    @beartype
    async def get_album(self, album_id: str) -> Any:
        """Récupère les détails d'un album"""
        result = await self._request("getAlbum", {"id": album_id})
        return result.get("album", {})

    @beartype
    async def get_artist(self, artist_id: str) -> Any:
        """Récupère les détails d'un artiste"""
        result = await self._request("getArtist", {"id": artist_id})
        return result.get("artist", {})

    @beartype
    async def get_random_songs(self, size: int = 10, genre: str | None = None) -> Any:
        """Récupère des morceaux aléatoires"""
        params: dict[str, Any] = {"size": size}
        if genre:
            params["genre"] = genre
        result = await self._request("getRandomSongs", params)
        return result.get("randomSongs", {}).get("song", [])

    @beartype
    async def get_genres(self) -> Any:
        """Liste tous les genres musicaux"""
        result = await self._request("getGenres")
        return result.get("genres", {}).get("genre", [])

    @beartype
    async def close(self) -> None:
        """Ferme le client HTTP"""
        await self.client.aclose()
