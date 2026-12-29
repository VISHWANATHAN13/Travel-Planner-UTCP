function readable(value) {
  return value?.replaceAll("_", " ");
}

export default function PlanningAdvice({ advice }) {
  if (!advice) {
    return null;
  }

  const { budget, transport } = advice;

  return (
    <section className="advice-section">
      <h3>Planning assessment</h3>
      <p className="itinerary-basis">
      {advice.itinerary_basis}
    </p>

      <article className="advice-panel">
        <h4>Budget</h4>

        <p>
          <strong>
            {budget.currency}{" "}
            {budget.per_person_per_day}
          </strong>{" "}
          per traveller per day
        </p>

        <p>
          Assessment: {readable(budget.level)}
        </p>

        <p>{budget.message}</p>

        {budget.warning && (
          <p className="advice-warning">
            {budget.warning}
          </p>
        )}

        {budget.suggested_adjustment && (
          <p className="advice-adjustment">
            <strong>Suggested adjustment:</strong>{" "}
            {budget.suggested_adjustment}
          </p>
        )}
      </article>

      <article className="advice-panel">
        <h4>Recommended transport</h4>

        <p>
          <strong>
            {readable(transport.mode)}
          </strong>
        </p>

        <p>{transport.summary}</p>

        <ul>
          {transport.reasons.map((reason) => (
            <li key={reason}>{reason}</li>
          ))}
        </ul>

        {transport.warning && (
          <p className="advice-warning">
            {transport.warning}
          </p>
        )}
      </article>
    </section>
  );
}