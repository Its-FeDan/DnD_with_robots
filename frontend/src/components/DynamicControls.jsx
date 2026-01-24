import { useState } from 'react';
import useGameStore from '../store/gameStore';

function DynamicControls() {
  const gameState = useGameStore((state) => state.gameState);
  const [controlValues, setControlValues] = useState({});

  if (!gameState || !gameState.dynamic_controls || gameState.dynamic_controls.length === 0) {
    return null;
  }

  const handleControlChange = (controlId, value) => {
    setControlValues((prev) => ({
      ...prev,
      [controlId]: value,
    }));
  };

  const renderControl = (control) => {
    const value = controlValues[control.id] ?? control.config.current ?? control.config.selected;

    switch (control.type) {
      case 'slider':
        return (
          <div key={control.id} className="dynamic-control">
            <label>{control.label}</label>
            <input
              type="range"
              min={control.config.min}
              max={control.config.max}
              step={control.config.step || 1}
              value={value}
              onChange={(e) => handleControlChange(control.id, parseInt(e.target.value))}
            />
            <span className="control-value">{value}</span>
            {control.description && <p className="control-description">{control.description}</p>}
          </div>
        );

      case 'switch':
        return (
          <div key={control.id} className="dynamic-control">
            <label>
              <input
                type="checkbox"
                checked={value}
                onChange={(e) => handleControlChange(control.id, e.target.checked)}
              />
              {control.label}
            </label>
            {control.description && <p className="control-description">{control.description}</p>}
          </div>
        );

      case 'button':
        return (
          <div key={control.id} className="dynamic-control">
            <button
              onClick={() => handleControlChange(control.id, Date.now())}
              className="control-button"
            >
              {control.label}
            </button>
            {control.description && <p className="control-description">{control.description}</p>}
          </div>
        );

      case 'radio':
        return (
          <div key={control.id} className="dynamic-control">
            <label>{control.label}</label>
            {control.config.options && control.config.options.map((option) => (
              <label key={option} className="radio-option">
                <input
                  type="radio"
                  name={control.id}
                  value={option}
                  checked={value === option}
                  onChange={(e) => handleControlChange(control.id, e.target.value)}
                />
                {option}
              </label>
            ))}
            {control.description && <p className="control-description">{control.description}</p>}
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="dynamic-controls-panel">
      <h3>Game Controls</h3>
      <div className="controls-container">
        {gameState.dynamic_controls.map((control) => renderControl(control))}
      </div>
    </div>
  );
}

export default DynamicControls;
