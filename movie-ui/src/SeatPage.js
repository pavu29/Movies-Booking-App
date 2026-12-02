import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
function SeatPage() {
  const { id } = useParams(); // movie id
  const [selectedSeats, setSelectedSeats] = useState([]);
  const [bookedSeats, setBookedSeats] = useState([]);
  const rows = ["A", "B", "C", "D"];
  const ticketPrice = 150;
  const totalAmount = selectedSeats.length * ticketPrice;
  useEffect(() => {
    fetch(`http://127.0.0.1:5000/booked-seats/${id}`)
      .then((res) => res.json())
      .then((data) => setBookedSeats(data.bookedSeats));
  }, [id]);
  const handleSeatClick = (seat) => {
    if (bookedSeats.includes(seat)) return;
    if (selectedSeats.includes(seat)) {
      setSelectedSeats(selectedSeats.filter((s) => s !== seat));
    } else {
      if (selectedSeats.length >= 10) {
        alert("Maximum 10 seats allowed");
        return;
      }
      setSelectedSeats([...selectedSeats, seat]);
    }
  };
  return (
    <div style={{ padding: "20px" }}>
      <h1>🎟 Select Your Seats</h1>
      {rows.map((row) => (
        <div key={row}>
          <h3>Row {row}</h3>
          {[1, 2, 3, 4, 5].map((num) => {
            const seat = `${row}${num}`;
            return (
              <button
                key={seat}
                onClick={() => handleSeatClick(seat)}
                style={{
                  margin: "5px",
                  padding: "10px",
                  backgroundColor: bookedSeats.includes(seat)
                    ? "red"
                    : selectedSeats.includes(seat)
                    ? "green"
                    : "white",
                  cursor: bookedSeats.includes(seat)
                    ? "not-allowed"
                    : "pointer"
                }}
              >
                {seat}
              </button>
            );
          })}
        </div>
      ))}
      <h2>Selected Seats: {selectedSeats.join(", ")}</h2>
      <h3>Ticket Price: ₹{ticketPrice}</h3>

<h3>Total Seats: {selectedSeats.length}</h3>

<h2>Total Amount: ₹{totalAmount}</h2>
      <button
        onClick={() => {
          fetch("http://127.0.0.1:5000/book-seats", {
            method: "POST",
            headers: {
              "Content-Type": "application/json"
            },
            body: JSON.stringify({
              seats: selectedSeats,
              movie_id: id
            })
          })
            .then((res) => res.json())
            .then((data) => {
              alert(data.message);

              // update UI instantly
              setBookedSeats([...bookedSeats, ...selectedSeats]);
              setSelectedSeats([]);
            });
        }}
      >
        Confirm Booking 🎟
      </button>
    </div>
  );
}
export default SeatPage;