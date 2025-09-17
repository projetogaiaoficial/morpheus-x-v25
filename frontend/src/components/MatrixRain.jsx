import { useEffect, useRef } from 'react';

const MatrixRain = () => {
  const containerRef = useRef(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const characters = 'アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    const columns = Math.floor(window.innerWidth / 20);
    const drops = [];

    // Initialize drops
    for (let i = 0; i < columns; i++) {
      drops[i] = 1;
    }

    const createColumn = (index) => {
      const column = document.createElement('div');
      column.className = 'matrix-column';
      column.style.left = `${index * 20}px`;
      column.style.animationDuration = `${Math.random() * 3 + 2}s`;
      column.style.animationDelay = `${Math.random() * 2}s`;
      
      let text = '';
      for (let i = 0; i < Math.floor(Math.random() * 20) + 10; i++) {
        text += characters.charAt(Math.floor(Math.random() * characters.length)) + '\n';
      }
      column.textContent = text;
      
      return column;
    };

    const animate = () => {
      // Clear existing columns
      container.innerHTML = '';
      
      // Create new columns
      for (let i = 0; i < columns; i++) {
        if (Math.random() > 0.98) { // Random chance to create a new column
          const column = createColumn(i);
          container.appendChild(column);
          
          // Remove column after animation
          setTimeout(() => {
            if (column.parentNode) {
              column.parentNode.removeChild(column);
            }
          }, 5000);
        }
      }
    };

    const interval = setInterval(animate, 100);

    return () => {
      clearInterval(interval);
    };
  }, []);

  return <div ref={containerRef} className="matrix-rain" />;
};

export default MatrixRain;

