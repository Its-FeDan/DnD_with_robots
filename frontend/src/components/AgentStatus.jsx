import useGameStore from '../store/gameStore';

function AgentStatus() {
  const agentStatuses = useGameStore((state) => state.agentStatuses);

  const activeAgents = Object.entries(agentStatuses).filter(
    ([_, status]) => status && status !== ''
  );

  if (activeAgents.length === 0) {
    return null;
  }

  return (
    <div className="agent-status-container">
      <h3>Agent Activity</h3>
      <div className="agent-status-list">
        {activeAgents.map(([agent, status]) => (
          <div key={agent} className="agent-status-item">
            <span className="agent-name">{agent}:</span>
            <span className="agent-status">{status}</span>
            <span className="loading-dots">...</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default AgentStatus;
