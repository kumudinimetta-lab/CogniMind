using UnityEngine;

[DefaultExecutionOrder(-100)]
public class VisualManager : MonoBehaviour
{
    public bool enableBackgroundRendering = false;

    void OnGUI()
    {
        if (!enableBackgroundRendering) return;
        // Draw blue sky (top 75% of screen)
        GUI.color = new Color(0.39f, 0.72f, 0.97f, 1f);
        GUI.DrawTexture(
            new Rect(0, 0, Screen.width, Screen.height * 0.75f),
            Texture2D.whiteTexture);

        // Draw 3 white clouds
        GUI.color = new Color(1f, 1f, 1f, 0.85f);
        
        // Cloud 1
        GUI.DrawTexture(
            new Rect(Screen.width * 0.15f, 
                     Screen.height * 0.12f, 120, 40),
            Texture2D.whiteTexture);
        GUI.DrawTexture(
            new Rect(Screen.width * 0.15f + 20, 
                     Screen.height * 0.12f - 20, 80, 40),
            Texture2D.whiteTexture);

        // Cloud 2
        GUI.DrawTexture(
            new Rect(Screen.width * 0.45f,
                     Screen.height * 0.08f, 150, 45),
            Texture2D.whiteTexture);
        GUI.DrawTexture(
            new Rect(Screen.width * 0.45f + 25,
                     Screen.height * 0.08f - 22, 100, 45),
            Texture2D.whiteTexture);

        // Cloud 3
        GUI.DrawTexture(
            new Rect(Screen.width * 0.72f,
                     Screen.height * 0.15f, 130, 40),
            Texture2D.whiteTexture);
        GUI.DrawTexture(
            new Rect(Screen.width * 0.72f + 15,
                     Screen.height * 0.15f - 18, 90, 40),
            Texture2D.whiteTexture);

        GUI.color = Color.white;

        // Draw green ground (bottom 25% of screen)
        GUI.color = new Color(0.24f, 0.63f, 0.24f, 1f);
        GUI.DrawTexture(
            new Rect(0, Screen.height * 0.75f, 
                     Screen.width, Screen.height * 0.25f),
            Texture2D.whiteTexture);

        // Draw darker green strip at the top of ground
        // to look like grass
        GUI.color = new Color(0.18f, 0.55f, 0.18f, 1f);
        GUI.DrawTexture(
            new Rect(0, Screen.height * 0.75f,
                     Screen.width, 15f),
            Texture2D.whiteTexture);

        // Reset color
        GUI.color = Color.white;
    }
}
