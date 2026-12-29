function describeWeather(code) {
  if (code === 0) return "Clear";
  if ([1, 2, 3].includes(code)) return "Partly cloudy";
  if ([45, 48].includes(code)) return "Fog";
  if (code >= 51 && code <= 67) return "Rain";
  if (code >= 71 && code <= 77) return "Snow";
  if (code >= 80 && code <= 82) return "Rain showers";
  if (code >= 95) return "Thunderstorm";

  return "Variable";
}

function formatDate(value) {
  return new Intl.DateTimeFormat("en-IN", {
    weekday: "short",
    day: "numeric",
    month: "short",
  }).format(new Date(`${value}T00:00:00Z`));
}

export default function WeatherForecast({ weather }) {
  if (!weather) {
    return null;
  }

  if (weather.status === "unavailable") {
    return (
      <section className="forecast-section">
        <h3>Weather forecast</h3>
        <p>{weather.message}</p>
      </section>
    );
  }

  return (
    <section className="forecast-section">
      <div className="forecast-heading">
        <h3>Weather forecast</h3>
        <small>{weather.source}</small>
      </div>

      <div className="forecast-list">
        {weather.days.map((day) => (
          <article className="forecast-day" key={day.date}>
            <strong>{formatDate(day.date)}</strong>
            <span>{describeWeather(day.weather_code)}</span>

            <span>
              {day.temperature_min}°C –{" "}
              {day.temperature_max}°C
            </span>

            <span>
              Rain:{" "}
              {day.precipitation_probability ?? "Unknown"}%
            </span>
          </article>
        ))}
      </div>
    </section>
  );
}