import WeatherForecast from "./WeatherForecast";
import PlanningAdvice from "./PlanningAdvice";
import PlaceDiscovery from "./PlaceDiscovery";
import ItineraryView from "./ItineraryView";
import BudgetPlan from "./BudgetPlan";
import HolidaySummary from "./HolidaySummary";
import CurrencyConversion from "./CurrencyConversion";

function readable(value) {
  return value?.replaceAll("_", " ");
}

export default function ResponseCard({
  response,
  onOptionSelect,
}) {
  const {
    trip,
    questions,
    weather,
    card_type: cardType,
  } = response;

  const displayedTransport =
  trip.transport_preference === "decide_for_me" &&
  response.advice
    ? response.advice.transport.mode
    : trip.transport_preference;

  return (
    <section className={`response-card ${cardType}`}>
      <h2>
        {cardType === "trip_summary"
          ? "Trip details are ready"
          : "Trip details"}
      </h2>

      <dl className="trip-summary-grid">
        <div>
          <dt>Destination</dt>
          <dd>{trip.destination || "Not provided"}</dd>
        </div>

        <div>
          <dt>Dates</dt>
          <dd>
            {trip.start_date && trip.end_date
              ? `${trip.start_date} to ${trip.end_date}`
              : "Not provided"}
          </dd>
        </div>

        <div>
          <dt>Travellers</dt>
          <dd>{trip.travelers ?? "Not provided"}</dd>
        </div>

        <div>
          <dt>Budget</dt>
          <dd>
            {trip.budget
              ? `${trip.currency || ""} ${trip.budget}`
              : "Not provided"}
          </dd>
        </div>

        <div>
          <dt>Interests</dt>
          <dd>
            {trip.interests?.length
              ? trip.interests.map(readable).join(", ")
              : "Not provided"}
          </dd>
        </div>

        <div>
          <dt>Transport</dt>
          {/* <dd>
            {readable(trip.transport_preference) ||
              "Not provided"}
          </dd> */}
          <dd>
          {readable(displayedTransport) || "Not provided"}
          </dd>
        </div>
      </dl>

      <CurrencyConversion conversion={response.currency_conversion}/>
      <PlanningAdvice advice={response.advice} />
      <BudgetPlan plan={response.budget_plan} />
      <HolidaySummary holidays={response.holidays} />
      <ItineraryView itinerary={response.itinerary} />
      <WeatherForecast weather={weather} />
      <PlaceDiscovery discovery={response.places} />

      {questions.length > 0 && (
        <div className="clarification-card">
          <strong>{questions[0].question}</strong>

          {questions[0].options.length > 0 && (
            <div className="option-list">
              {questions[0].options.map((option) => (
                <button
                  type="button"
                  className="option-button"
                  key={option}
                  onClick={() => onOptionSelect(option)}
                >
                  {readable(option)}
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  );
}
