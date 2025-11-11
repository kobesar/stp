# NFL Player Props Recommendation App

A full-stack web application that identifies value betting opportunities in NFL player props by comparing machine learning predictions to market lines.

![Tech Stack](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat&logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=flat&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)

## Features

- 🎯 **ML-Powered Predictions**: XGBoost models predict player performance across multiple prop types
- 📊 **Edge Detection**: Automatically calculates edge percentage between predictions and market lines
- 🎮 **Real-Time Data**: Fetches live prop lines from The Odds API and player stats from ESPN
- 📈 **Performance Analytics**: Historical player performance charts and trend analysis
- 🔍 **Advanced Filtering**: Filter recommendations by position, team, prop type, and confidence
- 🌙 **Dark Mode**: Built-in dark mode support for comfortable viewing
- 📱 **Responsive Design**: Mobile-first design works on all devices

## Tech Stack

### Backend
- **FastAPI**: Modern, fast API framework with automatic OpenAPI docs
- **PostgreSQL**: Robust relational database for storing player stats and props
- **Redis**: Caching layer for improved performance
- **SQLAlchemy**: ORM for database operations
- **XGBoost**: Machine learning library for predictions
- **APScheduler**: Automated data collection every 6 hours

### Frontend
- **React 18**: Modern React with hooks and concurrent features
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **React Query**: Powerful data fetching and caching
- **Recharts**: Beautiful, responsive charts
- **React Router**: Client-side routing

### Infrastructure
- **Docker Compose**: Orchestrates all services
- **Vite**: Fast development server and build tool

## Quick Start

### Prerequisites

- Docker and Docker Compose
- (Optional) The Odds API key from [https://the-odds-api.com/](https://the-odds-api.com/)

### Installation

1. **Clone the repository**

```bash
git clone <repository-url>
cd nfl-props-app
```

2. **Set up environment variables**

```bash
cp .env.example .env
```

Edit `.env` and add your API keys (optional for testing):

```env
ODDS_API_KEY=your_api_key_here
```

3. **Start the application**

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database on port 5432
- Redis cache on port 6379
- Backend API on port 8000
- Frontend app on port 5173

4. **Seed the database with sample data**

```bash
docker-compose exec backend python scripts/seed_data.py
```

5. **Access the application**

- Frontend: [http://localhost:5173](http://localhost:5173)
- Backend API docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- Backend health check: [http://localhost:8000/health](http://localhost:8000/health)

## API Endpoints

### Recommendations
- `GET /api/recommendations` - Get top recommended props
  - Query params: `position`, `team`, `prop_type`, `min_edge`, `min_confidence`, `limit`

### Props
- `GET /api/props/upcoming` - Get all upcoming props with filters
  - Query params: `position`, `team`, `prop_type`, `search`, `sort_by`, `limit`, `offset`

### Players
- `GET /api/players/{id}` - Get player details
- `GET /api/players/{id}/history` - Get player history with stats and props

### Games
- `GET /api/games/schedule` - Get game schedule
  - Query params: `week`, `season`, `team`, `upcoming_only`, `limit`

### Predictions
- `GET /api/predictions/{prop_id}` - Get detailed prediction breakdown

### Health
- `GET /health` - Check service health

## Machine Learning Model

### Features

The prediction model uses the following features:

- **Rolling Averages**: 3, 5, and 10-game averages for relevant stats
- **Home/Away Splits**: Performance differences by location
- **Opponent Defense Rankings**: Defensive strength against each position
- **Weather Factors**: Temperature, wind speed, and conditions
- **Rest Days**: Days since last game
- **Target Share**: For receivers, percentage of team targets
- **Consistency Metrics**: Standard deviation and coefficient of variation

### Prediction Process

1. **Feature Engineering**: Extract and calculate features for each prop
2. **Model Prediction**: XGBoost generates prediction with confidence intervals
3. **Edge Calculation**: `Edge % = (Prediction - Line) / Line × 100`
4. **Confidence Scoring**: Based on consistency, sample size, and risk factors
5. **Ranking**: Recommendations ranked by `Edge % × Confidence Score`

### Supported Prop Types

- Passing Yards
- Passing TDs
- Rushing Yards
- Rushing TDs
- Receiving Yards
- Receiving TDs
- Receptions

## Development

### Backend Development

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload
```

### Frontend Development

```bash
# Install dependencies
cd frontend
npm install

# Run development server
npm run dev

# Build for production
npm run build
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://nflprops:nflprops123@db:5432/nflprops` |
| `REDIS_URL` | Redis connection string | `redis://redis:6379/0` |
| `ODDS_API_KEY` | The Odds API key | None |
| `CACHE_TTL` | Cache time-to-live (seconds) | `900` (15 min) |
| `DATA_UPDATE_INTERVAL_HOURS` | Data refresh interval | `6` |
| `MIN_CONFIDENCE_SCORE` | Minimum confidence for recommendations | `0.6` |
| `MIN_EDGE_PERCENTAGE` | Minimum edge for recommendations | `5.0` |

## Data Sources

### The Odds API
- Real-time betting lines from major sportsbooks
- Player props across multiple markets
- Requires API key (free tier available)

### ESPN API / nfl-data-py
- Player statistics
- Game schedules
- Team information

## Responsible Gambling

⚠️ **IMPORTANT DISCLAIMER**

This application is for **educational and entertainment purposes only**.

- This tool does not guarantee profitable betting outcomes
- Past performance does not indicate future results
- Machine learning models can be inaccurate
- Only bet what you can afford to lose
- Gambling can be addictive - seek help if needed

**Resources:**
- National Council on Problem Gambling: 1-800-522-4700
- [https://www.ncpgambling.org/](https://www.ncpgambling.org/)

## License

This project is licensed under the MIT License.

---

**Remember: Bet responsibly. This is not financial advice.**
