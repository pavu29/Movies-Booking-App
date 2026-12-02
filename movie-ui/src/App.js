import { Routes, Route } from "react-router-dom";
import Home from "./Home";
import SeatPage from "./SeatPage";
function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/seat/:id" element={<SeatPage />} />
    </Routes>
  );
}
export default App;