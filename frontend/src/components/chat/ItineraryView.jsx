function readable(value) {
  return value?.replaceAll("_", " ");
}

export default function ItineraryView({
  itinerary,
}) {
  if (!itinerary) {
    return null;
  }

  if (itinerary.status === "unavailable") {
    return (
      <section className="itinerary-section">
        <h3>Itinerary</h3>
        <p>{itinerary.message}</p>
      </section>
    );
  }

  return (
    <section className="itinerary-section">
      <h3>Suggested itinerary</h3>

      {itinerary.basis && (
        <p className="itinerary-basis">
          {itinerary.basis}
        </p>
      )}

      <div className="itinerary-days">
        {itinerary.days.map((day) => (
          <article
            className="itinerary-day"
            key={day.date}
          >
            <header className="itinerary-day-header">
              <div>
                <strong>
                  Day {day.day_number}
                </strong>

                <span>{day.date}</span>

                <small>
                  Hotel departure:{" "}
                  {day.hotel_departure_time ||
                    "TBD"}
                  {" · "}
                  Estimated return:{" "}
                  {day.estimated_hotel_return_time ||
                    "TBD"}
                </small>
              </div>

              {day.precipitation_probability !=
                null && (
                <span>
                  Rain:{" "}
                  {
                    day
                      .precipitation_probability
                  }
                  %
                </span>
              )}
            </header>

            <ol className="activity-list">
              {day.activities.map(
                (activity) => (
                  <li
                    key={`${day.date}-${activity.order}-${activity.place_name}`}
                  >
                    <strong>
                      {activity.place_name}
                    </strong>
                    {activity.start_time &&
                      activity.end_time && (
                        <span>
                          {activity.start_time}–
                          {activity.end_time}
                        </span>
                      )}

                    <span>
                      {readable(
                        activity.category,
                      )}
                      {" · "}
                      {
                        activity
                          .estimated_visit_minutes
                      }{" "}
                      min
                    </span>

                    {activity
                      .travel_from_previous_minutes !=
                      null && (
                      <small>
                        From previous:{" "}
                        {
                          activity
                            .travel_from_previous_km
                        }{" "}
                        km /{" "}
                        {
                          activity
                            .travel_from_previous_minutes
                        }{" "}
                        min
                      </small>
                    )}

                    {activity.opening_hours && (
                      <small>
                        Published hours:{" "}
                        {
                          activity
                            .opening_hours
                        }
                      </small>
                    )}
                  </li>
                ),
              )}
            </ol>

            {day.lunch_start_time &&
              day.lunch_end_time && (
                <p className="schedule-note">
                  <strong>Lunch:</strong>{" "}
                  {day.lunch_start_time}–
                  {day.lunch_end_time}
                </p>
              )}

            {day.rest_periods?.length > 0 && (
              <p className="schedule-note">
                <strong>Rest:</strong>{" "}
                {day.rest_periods.join(", ")}
              </p>
            )}

            <footer>
              Between-activity driving:{" "}
              {day.total_travel_km} km /{" "}
              {day.total_travel_minutes} min
            </footer>

            {day.warning && (
              <p className="advice-warning">
                {day.warning}
              </p>
            )}

            {day.rain_fallback && (
              <p className="advice-warning">
                <strong>
                  Rain alternative:
                </strong>{" "}
                {day.rain_fallback}
              </p>
            )}
          </article>
        ))}
      </div>

      {itinerary.warnings?.length > 0 && (
        <div className="itinerary-disclaimers">
          <h4>Planning notes</h4>

          <ul>
            {itinerary.warnings.map(
              (warning) => (
                <li key={warning}>
                  {warning}
                </li>
              ),
            )}
          </ul>
        </div>
      )}

      {itinerary.sources?.length > 0 && (
        <p className="itinerary-sources">
          Sources:{" "}
          {itinerary.sources.join(", ")}
        </p>
      )}
    </section>
  );
}