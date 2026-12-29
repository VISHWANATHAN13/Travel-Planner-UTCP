import { useState } from "react";

import { startPlanning } from "../../api/planningApi";

const interestOptions = [
  "history",
  "food",
  "nature",
  "shopping",
  "art",
  "nightlife",
  "family",
];

const initialForm = {
  destination: "",
  start_date: "",
  end_date: "",
  travelers: 1,
  budget: "",
  currency: "INR",
  interests: [],
  transport_preference: "",
};

export default function PlannerPage() {
  const [form, setForm] = useState(initialForm);
  const [planningResult, setPlanningResult] = useState(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  function updateField(event) {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value,
    }));
  }

  function toggleInterest(interest) {
    setForm((current) => ({
      ...current,
      interests: current.interests.includes(interest)
        ? current.interests.filter((item) => item !== interest)
        : [...current.interests, interest],
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setPlanningResult(null);
    setIsLoading(true);

    const payload = {
      destination: form.destination || null,
      start_date: form.start_date || null,
      end_date: form.end_date || null,
      travelers: form.travelers
        ? Number(form.travelers)
        : null,
      budget: form.budget ? Number(form.budget) : null,
      currency: form.currency || null,
      interests: form.interests,
      transport_preference:
        form.transport_preference || null,
    };

    try {
      setPlanningResult(await startPlanning(payload));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="page">
      <section className="planner">
        <p className="eyebrow">UTCP travel assistant</p>
        <h1>Plan your city trip</h1>
        <p>
          Enter what you know. The planner will ask for
          anything important that is missing.
        </p>

        <form className="trip-form" onSubmit={handleSubmit}>
          <label>
            Destination city
            <input
              name="destination"
              value={form.destination}
              onChange={updateField}
              placeholder="Jaipur"
            />
          </label>

          <div className="form-grid">
            <label>
              Start date
              <input
                type="date"
                name="start_date"
                value={form.start_date}
                onChange={updateField}
              />
            </label>

            <label>
              End date
              <input
                type="date"
                name="end_date"
                value={form.end_date}
                onChange={updateField}
              />
            </label>

            <label>
              Travellers
              <input
                type="number"
                name="travelers"
                min="1"
                max="20"
                value={form.travelers}
                onChange={updateField}
              />
            </label>

            <label>
              Total budget
              <input
                type="number"
                name="budget"
                min="1"
                value={form.budget}
                onChange={updateField}
                placeholder="30000"
              />
            </label>

            <label>
              Currency
              <input
                name="currency"
                maxLength="3"
                value={form.currency}
                onChange={updateField}
              />
            </label>

            <label>
              Local transport
              <select
                name="transport_preference"
                value={form.transport_preference}
                onChange={updateField}
              >
                <option value="">Choose later</option>
                <option value="walking">Walking</option>
                <option value="public_transport">
                  Public transport
                </option>
                <option value="taxi">Taxi</option>
                <option value="rental_car">
                  Rental car
                </option>
                <option value="mixed">Mixed</option>
                <option value="decide_for_me">
                  Let the planner decide
                </option>
              </select>
            </label>
          </div>

          <fieldset>
            <legend>Interests</legend>

            <div className="interest-list">
              {interestOptions.map((interest) => (
                <label key={interest}>
                  <input
                    type="checkbox"
                    checked={form.interests.includes(interest)}
                    onChange={() => toggleInterest(interest)}
                  />
                  {interest}
                </label>
              ))}
            </div>
          </fieldset>

          <button disabled={isLoading}>
            {isLoading ? "Checking trip..." : "Continue"}
          </button>
        </form>

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        {planningResult?.status === "ready" && (
          <section className="result-card success">
            <h2>Trip information is ready</h2>
            <p>
              Session: {planningResult.session_id}
            </p>
          </section>
        )}

        {planningResult?.status ===
          "needs_clarification" && (
          <section className="result-card">
            <h2>We need a few more details</h2>

            <ul>
              {planningResult.questions.map((question) => (
                <li key={question.field}>
                  {question.question}
                </li>
              ))}
            </ul>
          </section>
        )}
      </section>
    </main>
  );
}