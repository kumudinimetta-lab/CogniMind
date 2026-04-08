using UnityEngine;

public class HUDManager : MonoBehaviour
{
    void OnGUI()
    {
        if (GameManager.Instance == null) return;

        GUIStyle style = new GUIStyle(GUI.skin.label);
        style.fontSize = 28;
        style.fontStyle = FontStyle.Bold;
        style.normal.textColor = Color.white;

        // Score top left
        GUI.Label(new Rect(20, 20, 200, 50),
            "Score: " + GameManager.Instance.score, style);

        // Timer top right
        int timeLeft = Mathf.CeilToInt(
            GameManager.Instance.timeRemaining);
        GUI.Label(new Rect(Screen.width - 200, 20, 180, 50),
            "Time: " + timeLeft + "s", style);

        // Coins top center
        GUI.Label(new Rect(Screen.width/2 - 80, 20, 200, 50),
            "Coins: " + 
            GameManager.Instance.coinsCollected, style);

        // Game over overlay
        if (!GameManager.Instance.gameActive &&
            GameManager.Instance.sessionDuration > 1f)
        {
            float w = 500, h = 250;
            float x = (Screen.width - w) / 2;
            float y = (Screen.height - h) / 2;

            GUI.color = new Color(0, 0, 0, 0.85f);
            GUI.DrawTexture(new Rect(x, y, w, h),
                Texture2D.whiteTexture);
            GUI.color = Color.white;

            GUIStyle bigStyle = new GUIStyle(style);
            bigStyle.fontSize = 36;
            bigStyle.alignment = TextAnchor.MiddleCenter;

            GUIStyle subStyle = new GUIStyle(style);
            subStyle.fontSize = 24;
            subStyle.alignment = TextAnchor.MiddleCenter;

            GUI.Label(new Rect(x, y + 30, w, 70),
                "GAME OVER", bigStyle);
            GUI.Label(new Rect(x, y + 110, w, 50),
                "Final Score: " + 
                GameManager.Instance.score, subStyle);
            GUI.Label(new Rect(x, y + 160, w, 50),
                "Coins: " + 
                GameManager.Instance.coinsCollected +
                "  |  Accuracy: " + 
                GetAccuracy() + "%", subStyle);
        }
    }

    string GetAccuracy()
    {
        if (GameManager.Instance == null) return "0";
        int total = GameManager.Instance.correctAnswers +
                    GameManager.Instance.wrongAnswers;
        if (total == 0) return "0";
        float acc = (float)GameManager.Instance.correctAnswers 
                    / total * 100f;
        return Mathf.RoundToInt(acc).ToString();
    }
}
