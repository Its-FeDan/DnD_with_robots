import useGameStore from '../store/gameStore';

function InventoryPanel({ characterId }) {
  const gameState = useGameStore((state) => state.gameState);

  if (!gameState || !characterId) {
    return null;
  }

  const character = gameState.characters[characterId];
  if (!character) {
    return null;
  }

  const getItemDetails = (itemId) => {
    return gameState.codex.items.find((item) => item.id === itemId);
  };

  return (
    <div className="inventory-panel">
      <h3>Inventory - {character.name}</h3>
      <div className="inventory-grid">
        {character.inventory && character.inventory.length > 0 ? (
          character.inventory.map((invItem) => {
            const item = getItemDetails(invItem.item_id) || {
              name: invItem.item_id.replace(/_/g, ' '),
              rarity: 'unknown',
              description: 'Taken in play; not from the original item list.',
            };

            return (
              <div key={invItem.item_id} className="inventory-item">
                {item.icon_url && (
                  <img src={item.icon_url} alt={item.name} className="item-icon" />
                )}
                <div className="item-info">
                  <div className="item-name">{item.name}</div>
                  <div className="item-quantity">x{invItem.quantity}</div>
                  <div className="item-rarity">{item.rarity}</div>
                </div>
                <div className="item-description">{item.description}</div>
              </div>
            );
          })
        ) : (
          <div className="empty-inventory">No items</div>
        )}
      </div>
    </div>
  );
}

export default InventoryPanel;
