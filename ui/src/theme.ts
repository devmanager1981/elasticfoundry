// Custom Elastic Foundry Theme
export const foundryColors = {
  primary: '#0055FF',      // Electric Blue
  accent: '#F04E98',       // Magenta
  success: '#00BFB3',      // Teal
  danger: '#BD271E',       // Red
  warning: '#FEC514',      // Yellow
  text: '#343741',         // Dark Gray
  subdued: '#69707D',      // Medium Gray
  background: '#FFFFFF',   // White
  lightShade: '#F5F7FA',   // Light Gray
};

export const foundryStyles = {
  panel: {
    background: foundryColors.background,
    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
    borderRadius: '8px',
  },
  header: {
    background: `linear-gradient(135deg, ${foundryColors.primary} 0%, ${foundryColors.accent} 100%)`,
    color: foundryColors.background,
  },
  card: {
    border: `2px solid ${foundryColors.lightShade}`,
    transition: 'all 0.3s ease',
    cursor: 'pointer',
    '&:hover': {
      borderColor: foundryColors.primary,
      transform: 'translateY(-2px)',
      boxShadow: '0 4px 12px rgba(0, 85, 255, 0.2)',
    },
  },
};
