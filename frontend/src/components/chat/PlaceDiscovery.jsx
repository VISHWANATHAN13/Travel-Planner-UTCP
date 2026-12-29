function readable(value) {
  return value?.replaceAll("_", " ");
}

export default function PlaceDiscovery({ discovery }) {
  if (!discovery) {
    return null;
  }

  if (discovery.status === "unavailable") {
    return (
      <section className="places-section">
        <h3>Nearby places</h3>
        <p>{discovery.message}</p>
      </section>
    );
  }

  return (
    <section className="places-section">
      <div className="places-heading">
        <h3>Nearby places</h3>
        <small>{discovery.source}</small>
      </div>

      <div className="places-list">
        {discovery.places.map((place) => (
          <article
            className="place-card"
            key={`${place.osm_type}-${place.osm_id}`}
          >
            <strong>{place.name}</strong>
            <span>{readable(place.category)}</span>
          </article>
        ))}
      </div>
    </section>
  );
}
