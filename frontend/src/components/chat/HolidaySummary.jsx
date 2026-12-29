function formatHolidayDate(value) {
  return new Intl.DateTimeFormat("en-IN", {
    weekday: "short",
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(`${value}T00:00:00`));
}

export default function HolidaySummary({
  holidays,
}) {
  if (!holidays) {
    return null;
  }

  if (holidays.status === "unavailable") {
    return (
      <section className="holidays-section">
        <h3>Public holidays</h3>
        <p>{holidays.message}</p>
      </section>
    );
  }

  return (
    <section className="holidays-section">
      <div className="holidays-heading">
        <h3>Public holidays</h3>
        <small>{holidays.source}</small>
      </div>

      {holidays.holidays.length === 0 ? (
        <p>
          No matching public holidays occur during
          the selected trip dates.
        </p>
      ) : (
        <div className="holiday-list">
          {holidays.holidays.map((holiday) => (
            <article
              className="holiday-card"
              key={`${holiday.date}-${holiday.name}`}
            >
              <strong>{holiday.name}</strong>

              <span>
                {formatHolidayDate(holiday.date)}
              </span>

              {holiday.holiday_type && (
                <small>
                  {holiday.holiday_type.replaceAll(
                    "_",
                    " ",
                  )}
                </small>
              )}

              {holiday.region && (
                <small>{holiday.region}</small>
              )}
            </article>
          ))}
        </div>
      )}

      <p className="holiday-disclaimer">
        Holiday dates and business closures can vary
        locally. Confirm attraction and transport
        availability before travel.
      </p>
    </section>
  );
}