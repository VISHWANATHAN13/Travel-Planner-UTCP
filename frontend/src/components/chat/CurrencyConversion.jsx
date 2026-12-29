function formatMoney(value, currency) {
  if (
    value === null ||
    value === undefined ||
    !currency
  ) {
    return "Unavailable";
  }

  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency,
    maximumFractionDigits: 2,
  }).format(value);
}

export default function CurrencyConversion({
  conversion,
}) {
  if (!conversion) {
    return null;
  }

  if (conversion.status === "unavailable") {
    return (
      <section className="currency-section">
        <h3>Currency conversion</h3>
        <p>{conversion.message}</p>
      </section>
    );
  }

  const sameCurrency =
    conversion.source_currency ===
    conversion.target_currency;

  return (
    <section className="currency-section">
      <div className="currency-heading">
        <h3>Currency conversion</h3>
        <small>{conversion.source}</small>
      </div>

      {sameCurrency ? (
        <p>
          Your budget already uses{" "}
          <strong>
            {conversion.target_currency}
          </strong>
          . No conversion is required.
        </p>
      ) : (
        <div className="currency-panel">
          <p>
            <strong>
              {formatMoney(
                conversion.original_amount,
                conversion.source_currency,
              )}
            </strong>
            {" → "}
            <strong>
              {formatMoney(
                conversion.converted_amount,
                conversion.target_currency,
              )}
            </strong>
          </p>

          <p>
            1 {conversion.source_currency} ={" "}
            {conversion.exchange_rate}{" "}
            {conversion.target_currency}
          </p>

          {conversion.rate_date && (
            <small>
              Reference-rate date:{" "}
              {conversion.rate_date}
            </small>
          )}
        </div>
      )}

      <p className="currency-disclaimer">
        This is a reference exchange rate. Banks,
        cards and cash exchanges may apply different
        rates and fees.
      </p>
    </section>
  );
}