from mcp.server.fastmcp import FastMCP
import httpx
import os

mcp = FastMCP("football-scraper")

# API Configuration
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:3000/api/v1")


async def make_api_request(endpoint: str, params: dict = None) -> str:
    """Make a request to the football-scraper API."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_BASE_URL}{endpoint}",
            params=params,
            headers={
                "Content-Type": "application/json",
                "Accept-Encoding": "gzip",
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.text


@mcp.tool()
async def get_live_matches() -> str:
    """Get all currently live football matches.
    
    Returns live matches grouped by league with current scores and match details.
    """
    return await make_api_request("/matches/live")


@mcp.tool()
async def get_today_matches() -> str:
    """Get all football matches scheduled for today.
    
    Returns today's matches grouped by league with match times and details.
    """
    return await make_api_request("/matches/today")


@mcp.tool()
async def get_matches(
    league_id: str = None,
    status: str = None,
    country: str = None,
    category: str = None,
    team: str = None,
    date: str = None,
    date_from: str = None,
    date_to: str = None,
    page: int = 1,
    limit: int = 50,
    sort: str = None,
) -> str:
    """Get football matches with flexible filtering options.
    
    Args:
        league_id: Filter by league ID (e.g., 'premier-league', 'la-liga')
        status: Filter by status: 'live', 'upcoming', 'finished'
        country: Filter by country name (e.g., 'England', 'Spain')
        category: Filter by category: 'domestic', 'european', 'international'
        team: Filter by team name (fuzzy search)
        date: Filter by specific date (YYYY-MM-DD)
        date_from: Start date for range (YYYY-MM-DD)
        date_to: End date for range (YYYY-MM-DD)
        page: Page number for pagination (default: 1)
        limit: Items per page (default: 50)
        sort: Sort order: 'time_asc', 'time_desc'
    
    Returns:
        JSON string with matches array and pagination info.
    """
    params = {
        "page": page,
        "limit": limit,
    }
    
    if league_id:
        params["leagueId"] = league_id
    if status:
        params["status"] = status
    if country:
        params["country"] = country
    if category:
        params["category"] = category
    if team:
        params["team"] = team
    if date:
        params["date"] = date
    if date_from:
        params["dateFrom"] = date_from
    if date_to:
        params["dateTo"] = date_to
    if sort:
        params["sort"] = sort
    
    return await make_api_request("/matches", params)


@mcp.tool()
async def search_matches(team: str, limit: int = 20, page: int = 1) -> str:
    """Search football matches by team name.
    
    Args:
        team: Team name to search for (required)
        limit: Maximum number of results (default: 20)
        page: Page number for pagination (default: 1)
    
    Returns:
        JSON string with matching matches and pagination info.
    """
    params = {
        "team": team,
        "limit": limit,
        "page": page,
    }
    return await make_api_request("/matches/search", params)


@mcp.tool()
async def get_match_by_id(match_id: str) -> str:
    """Get detailed information about a specific football match.
    
    Args:
        match_id: Match ID (MongoDB _id or external ID like 'sofa_14317728')
    
    Returns:
        JSON string with match details including teams, scores, and metadata.
    """
    return await make_api_request(f"/matches/{match_id}")


@mcp.tool()
async def get_match_odds(match_id: str) -> str:
    """Get betting odds for a specific football match.
    
    Args:
        match_id: Match ID (MongoDB _id or external ID like 'sofa_14317728')
    
    Returns:
        JSON string with betting odds from various bookmakers.
    """
    return await make_api_request(f"/matches/{match_id}/odds")


@mcp.tool()
async def get_head_to_head(team1: str, team2: str, limit: int = 10) -> str:
    """Get head-to-head matches between two teams.
    
    Args:
        team1: First team name (required)
        team2: Second team name (required)
        limit: Maximum number of historical matches (default: 10)
    
    Returns:
        JSON string with historical matches and H2H statistics.
    """
    params = {
        "team1": team1,
        "team2": team2,
        "limit": limit,
    }
    return await make_api_request("/matches/h2h", params)


@mcp.tool()
async def get_leagues(category: str = None, country: str = None) -> str:
    """Get all supported football leagues.
    
    Args:
        category: Filter by category: 'domestic', 'european', 'international'
        country: Filter by country name (e.g., 'England', 'Spain')
    
    Returns:
        JSON string with list of leagues including id, name, country, and category.
    """
    params = {}
    if category:
        params["category"] = category
    if country:
        params["country"] = country
    
    return await make_api_request("/leagues", params)


@mcp.tool()
async def get_league_by_id(league_id: str) -> str:
    """Get detailed information about a specific league.
    
    Args:
        league_id: League ID (e.g., 'premier-league', 'la-liga', 'champions-league')
    
    Returns:
        JSON string with league details including name, country, and category.
    """
    return await make_api_request(f"/leagues/{league_id}")


@mcp.tool()
async def get_standings(season: str = None) -> str:
    """Get standings for all leagues.
    
    Args:
        season: Filter by season (e.g., '2024-2025')
    
    Returns:
        JSON string with standings for all leagues.
    """
    params = {}
    if season:
        params["season"] = season
    
    return await make_api_request("/standings", params)


@mcp.tool()
async def get_league_standings(league_id: str, season: str = None) -> str:
    """Get standings for a specific league.
    
    Args:
        league_id: League ID (e.g., 'premier-league', 'la-liga')
        season: Filter by season (e.g., '2024-2025')
    
    Returns:
        JSON string with league table including team positions, points, and stats.
    """
    params = {}
    if season:
        params["season"] = season
    
    return await make_api_request(f"/standings/{league_id}", params)


@mcp.tool()
async def get_team_standing(team_name: str) -> str:
    """Get standing information for a specific team across all leagues.
    
    Args:
        team_name: Team name to search for (e.g., 'Manchester City', 'Real Madrid')
    
    Returns:
        JSON string with team's position and stats in their respective league(s).
    """
    return await make_api_request(f"/standings/team/{team_name}")


@mcp.tool()
async def get_stats() -> str:
    """Get comprehensive statistics about matches in the database.
    
    Returns:
        JSON string with total matches, live matches, matches by status,
        competitions breakdown, and scheduled matches info.
    """
    return await make_api_request("/stats")


@mcp.tool()
async def get_health() -> str:
    """Get API health status and system information.
    
    Returns:
        JSON string with API status, uptime, database connection status,
        memory usage, and scraper status.
    """
    return await make_api_request("/health")


@mcp.tool()
async def get_health_stats() -> str:
    """Get detailed scraping statistics for the last 24 hours.
    
    Returns:
        JSON string with scraping logs, success rates, error counts,
        and performance metrics by source.
    """
    return await make_api_request("/health/stats")


def main():
    mcp.run()


if __name__ == "__main__":
    main()
