export interface TipConfig {
  id: string;
  title: string;
  content: string;
  icon?: string;
  screen: string;
  position?: 'top-right' | 'bottom-right';
  contextual?: boolean; // If true, only show when specific conditions are met
}

export const tips: TipConfig[] = [
  {
    id: 'world-state-intro',
    title: 'Reflection',
    content: 'The world state reflects the consequences of your choices. Here you can see how your decisions ripple through time, affecting regions and shaping the philosophical landscape of your journey.',
    icon: '🌊',
    screen: 'world-state',
    position: 'top-right',
  },
  {
    id: 'world-state-empty',
    title: 'Consider This',
    content: 'Your world state is empty, like a blank canvas. As you make choices in dialogue with mentors, your actions will begin to shape the world around you. Each decision creates ripples that extend beyond the immediate moment.',
    icon: '🎨',
    screen: 'world-state',
    position: 'top-right',
    contextual: true,
  },
  {
    id: 'world-state-queue',
    title: 'Wisdom',
    content: 'You have pending consequences waiting to unfold. Click "Process Queue" to see how your past decisions manifest in the present. Some consequences are immediate, while others take time to reveal their full impact.',
    icon: '⏳',
    screen: 'world-state',
    position: 'top-right',
    contextual: true,
  },
  {
    id: 'dialogue-intro',
    title: 'Reflection',
    content: 'In dialogue, there are no wrong answers—only different paths of understanding. Each response deepens your relationship with your mentor and shapes your philosophical journey. Choose thoughtfully, for your words echo through the world.',
    icon: '💭',
    screen: 'dialogue',
    position: 'top-right',
  },
  {
    id: 'dialogue-choices',
    title: 'Consider This',
    content: 'Your choices in dialogue have consequences beyond the conversation. They affect your relationships, your philosophical profile, and the world state. Each option represents a different way of engaging with the philosophical questions before you.',
    icon: '🎯',
    screen: 'dialogue',
    position: 'top-right',
    contextual: true,
  },
  {
    id: 'time-management-intro',
    title: 'Reflection',
    content: 'Attention is finite, like the hours in a day. How you allocate your attention points shapes not just your journey, but the world around you. Some activities require more presence than others—choose wisely where to invest your focus.',
    icon: '⏰',
    screen: 'time-management',
    position: 'top-right',
  },
  {
    id: 'time-attention-points',
    title: 'Wisdom',
    content: 'Your attention points are running low. Remember that rest and reflection are also valuable uses of your time. Sometimes, the wisest choice is to pause and contemplate rather than to act.',
    icon: '🧘',
    screen: 'time-management',
    position: 'top-right',
    contextual: true,
  },
  {
    id: 'regions-intro',
    title: 'Reflection',
    content: 'Each region holds its own wisdom and responds differently to your presence. Explore different places to discover how various philosophical traditions manifest in the world. Your choices in each region create unique consequences.',
    icon: '🗺️',
    screen: 'regions',
    position: 'top-right',
  },
  {
    id: 'regions-exploration',
    title: 'Consider This',
    content: 'You have not yet selected a region. Each region offers different experiences and philosophical perspectives. Choose a region to begin exploring and see how your journey unfolds in that particular landscape.',
    icon: '📍',
    screen: 'regions',
    position: 'top-right',
    contextual: true,
  },
  {
    id: 'relationships-intro',
    title: 'Reflection',
    content: 'Your relationships with mentors evolve through dialogue and shared experiences. Understanding, trust, and impact grow over time as you engage with different philosophical perspectives. Each relationship is a unique journey of discovery.',
    icon: '🤝',
    screen: 'relationships',
    position: 'top-right',
  },
  {
    id: 'profile-intro',
    title: 'Reflection',
    content: 'Your philosophical profile reflects your alignment with different traditions. It emerges naturally from your choices and is not something to be optimized, but rather discovered. There are no right or wrong alignments—only authentic expressions of your journey.',
    icon: '📊',
    screen: 'profile',
    position: 'top-right',
  },
  {
    id: 'game-screen-intro',
    title: 'Reflection',
    content: 'This is your main game screen, where dialogue unfolds and your journey takes shape. Use the navigation to explore regions, manage your time, view relationships, and check your philosophical profile. Each element connects to create your unique experience.',
    icon: '🎮',
    screen: 'game',
    position: 'top-right',
  },
];

export function getTipsForScreen(screenName: string): TipConfig[] {
  return tips.filter((tip) => tip.screen === screenName);
}

export function getTipById(tipId: string): TipConfig | undefined {
  return tips.find((tip) => tip.id === tipId);
}

