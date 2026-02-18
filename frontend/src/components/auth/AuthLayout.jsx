/**
 * AuthLayout Component
 * Wrapper with background effects for auth pages
 */

import PixelBlast from '../effects/PixelBlast';

const AuthLayout = ({ children }) => {
  return (
    <div className="relative min-h-screen w-full bg-cc-black overflow-hidden">
      <PixelBlast
        variant="square"
        pixelSize={6}
        color="#B19EEF"
        patternScale={1.6}
        patternDensity={1}
        pixelSizeJitter={0}
        enableRipples
        rippleSpeed={0.6}
        rippleThickness={0.2}
        rippleIntensityScale={2.2}
        liquid={false}
        liquidStrength={0.12}
        liquidRadius={1.2}
        liquidWobbleSpeed={5}
        speed={0.7}
        intensityScale={1.6}
        edgeFade={0.12}
        transparent
      />

      <div className="absolute inset-0 z-[1] pointer-events-none bg-[radial-gradient(circle_at_top,_rgba(177,158,239,0.18),_transparent_55%)]" />
      <div className="absolute inset-0 z-[1] pointer-events-none bg-[radial-gradient(circle_at_bottom,_rgba(177,158,239,0.12),_transparent_60%)]" />

      <div className="relative z-10 flex items-center justify-center min-h-screen p-4">
        {children}
      </div>
    </div>
  );
};

export default AuthLayout;
