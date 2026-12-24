# Assignment 7 — Task Specification (Whiteboard)

**Topic:** Surface Plasmon Resonance (SPR) Biosensor Simulator (Kretschmer Geometry)

## Whiteboard Requirements
1. **Geometry:** Kretschmer prism-coupling configuration (glass prism, thin gold film, bio-recognition interface, aqueous buffer).
2. **Bio-recognition system:** An antigen-antibody pair attached to the gold film — **Human IgG (immobilized antigen) / Anti-Human IgG (target antibody)** in PBS buffer.
3. **Inputs:**
   - Wavelength of the incident light ($\lambda$, nm)
   - Range of incident angle of light ($[\theta_{\min}, \theta_{\max}]$, degrees)
   - Concentration range of the antibody ($[C_{\min}, C_{\max}]$, nM, or explicit concentration list)
4. **Output:**
   - Reflection vs. angle plot ($R_p(\theta)$ vs. $\theta$) showing the SPR reflection valley and angular shift across antibody concentrations.
5. **Analysis Questions:**
   - How does the wavelength affect the reflection valley?
   - How does the concentration of antibodies affect the reflection valley?
