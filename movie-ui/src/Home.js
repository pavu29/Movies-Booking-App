import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

function Home() {
  const [movies, setMovies] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    fetch("http://127.0.0.1:5000/movies")
      .then((res) => res.json())
      .then((data) => setMovies(data));
  }, []);

  return (
    <div style={{ padding: "20px" }}>
      <h1>🎬 Movie Booking App</h1>

      {movies.map((movie) => (
        <div
          key={movie.id}
          style={{
            border: "1px solid #ccc",
            borderRadius: "10px",
            padding: "15px",
            marginBottom: "15px"
          }}
        >
          <h2>{movie.title}</h2>
          <p>{movie.description}</p>

          <button
            onClick={() => navigate(`/seat/${movie.id}`)}
          >
            Book Now 🎟
          </button>
        </div>
      ))}
    </div>
  );
}

export default Home;