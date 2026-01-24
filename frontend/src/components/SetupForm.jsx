import { useState } from 'react';
import LoadGameButton from './LoadGameButton';

function SetupForm({ onSubmit, onLoadGame }) {
  const [formData, setFormData] = useState({
    adventure_length_minutes: 20,
    party_size: '',
    theme: '',
    player_background: '',
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    // Convert empty strings to null for optional fields
    const submitData = {
      adventure_length_minutes: parseInt(formData.adventure_length_minutes) || 20,
      party_size: formData.party_size ? parseInt(formData.party_size) : null,
      theme: formData.theme || null,
      player_background: formData.player_background || null,
    };

    onSubmit(submitData);
  };

  return (
    <div className="setup-form-container">
      <h1>Create Your Adventure</h1>
      <form onSubmit={handleSubmit} className="setup-form">
        <div className="form-group">
          <label htmlFor="adventure_length_minutes">
            Adventure Length (minutes) *
          </label>
          <input
            type="number"
            id="adventure_length_minutes"
            name="adventure_length_minutes"
            value={formData.adventure_length_minutes}
            onChange={handleChange}
            min="5"
            max="180"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="party_size">Party Size (optional)</label>
          <input
            type="number"
            id="party_size"
            name="party_size"
            value={formData.party_size}
            onChange={handleChange}
            min="1"
            max="6"
            placeholder="e.g., 3"
          />
        </div>

        <div className="form-group">
          <label htmlFor="theme">Adventure Theme (optional)</label>
          <input
            type="text"
            id="theme"
            name="theme"
            value={formData.theme}
            onChange={handleChange}
            placeholder="e.g., Dark Fantasy, Sci-Fi, Post-Apocalyptic"
          />
        </div>

        <div className="form-group">
          <label htmlFor="player_background">Your Background (optional)</label>
          <textarea
            id="player_background"
            name="player_background"
            value={formData.player_background}
            onChange={handleChange}
            placeholder="Describe your character's background story..."
            rows="4"
          />
        </div>

        <button type="submit" className="submit-button">
          Start Adventure
        </button>

        <div style={{ marginTop: '1rem', textAlign: 'center' }}>
          <span style={{ color: '#888' }}>or</span>
        </div>

        <LoadGameButton onLoadGame={onLoadGame} />
      </form>
    </div>
  );
}

export default SetupForm;
