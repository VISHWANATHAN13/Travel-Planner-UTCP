function formatMoney(value, currency) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency,
    maximumFractionDigits: 0,
  }).format(value);
}

export default function BudgetPlan({ plan }) {
  if (!plan) {
    return null;
  }

  if (plan.status === "unavailable") {
    return (
      <section className="budget-plan">
        <h3>Budget plan</h3>
        <p>{plan.message}</p>
      </section>
    );
  }

  return (
    <section className="budget-plan">
      <h3>Adjusted budget plan</h3>

      <p>
        {plan.planned_days} days ·{" "}
        {plan.planned_nights} nights ·{" "}
        {formatMoney(
          plan.per_person_per_day,
          plan.currency,
        )}{" "}
        per traveller/day
      </p>

      <div className="budget-grid">
        {plan.allocations.map((allocation) => (
          <article key={allocation.category}>
            <div>
              <strong>{allocation.category}</strong>
              <span>{allocation.percentage}%</span>
            </div>

            <p>
              {formatMoney(
                allocation.amount,
                plan.currency,
              )}
            </p>

            <small>
              {formatMoney(
                allocation.per_person,
                plan.currency,
              )}{" "}
              per traveller
            </small>

            <small>{allocation.note}</small>
          </article>
        ))}
      </div>

      <p className="budget-disclaimer">
        {plan.disclaimer}
      </p>
    </section>
  );
}