using UnityEngine;
using System.Collections.Generic;

public class GameRenderer : MonoBehaviour
{
    public static GameRenderer Instance { get; private set; }

    private Vector2 playerPos;
    private float playerWidth = 40f;
    private float playerHeight = 50f;
    private bool isGrounded = false;
    private float playerVelocityY = 0f;
    private float gravity = 800f;
    private float jumpForce = -400f;
    private float moveSpeed = 200f;
    private bool initialized = false;

    private List<Rect> coins = new List<Rect>();
    private List<Rect> bombs = new List<Rect>();
    private float coinSpawnTimer = 0f;
    private float bombSpawnTimer = 0f;
    private float coinSpawnInterval = 2f;
    private float bombSpawnInterval = 4f;
    private float coinSpeed = 250f;
    private float bombSpeed = 320f;
    private float objectSize = 35f;

    void Awake()
    {
        Instance = this;
    }

    void Initialize()
    {
        float groundY = Screen.height * 0.75f 
                        - playerHeight - 5f;
        playerPos = new Vector2(150f, groundY);
        initialized = true;
    }

    // Flag to cleanly disable the duplicate GUI gameplay mode
    public bool enableLegacyGUI = false;

    void Update()
    {
        if (!enableLegacyGUI) return;
        if (!initialized) Initialize();
        if (GameManager.Instance == null) return;

        float groundY = Screen.height * 0.75f 
                        - playerHeight - 5f;
        float dt = Time.deltaTime;
        bool active = GameManager.Instance.gameActive;

        // Always handle input so player feels responsive
        if (active)
        {
            // Horizontal movement (Disabled to prevent input duplication)
            /*
            if (Input.GetKey(KeyCode.LeftArrow) ||
                Input.GetKey(KeyCode.A))
                playerPos.x -= moveSpeed * dt;
            if (Input.GetKey(KeyCode.RightArrow) ||
                Input.GetKey(KeyCode.D))
                playerPos.x += moveSpeed * dt;
            */

            playerPos.x = Mathf.Clamp(playerPos.x,
                0, Screen.width - playerWidth);

            // Gravity
            if (!isGrounded)
            {
                playerVelocityY += gravity * dt;
                playerPos.y += playerVelocityY * dt;
            }

            // Ground collision
            if (playerPos.y >= groundY)
            {
                playerPos.y = groundY;
                playerVelocityY = 0f;
                isGrounded = true;
            }

            // Jump (Disabled to prevent input duplication)
            /*
            if ((Input.GetKeyDown(KeyCode.Space) ||
                 Input.GetKeyDown(KeyCode.UpArrow))
                 && isGrounded)
            {
                playerVelocityY = jumpForce;
                isGrounded = false;
            }
            */

            // Spawn coins
            coinSpawnTimer += dt;
            if (coinSpawnTimer >= coinSpawnInterval)
            {
                coinSpawnTimer = 0f;
                float y = Random.Range(
                    Screen.height * 0.2f,
                    Screen.height * 0.68f);
                coins.Add(new Rect(
                    Screen.width + objectSize,
                    y, objectSize, objectSize));
            }

            // Spawn bombs
            bombSpawnTimer += dt;
            if (bombSpawnTimer >= bombSpawnInterval)
            {
                bombSpawnTimer = 0f;
                float y = Random.Range(
                    Screen.height * 0.2f,
                    Screen.height * 0.68f);
                bombs.Add(new Rect(
                    Screen.width + objectSize,
                    y, objectSize, objectSize));
            }

            // Move coins
            for (int i = coins.Count - 1; i >= 0; i--)
            {
                Rect c = coins[i];
                c.x -= coinSpeed * dt;
                coins[i] = c;
                if (coins[i].x + objectSize < 0)
                    coins.RemoveAt(i);
            }

            // Move bombs
            for (int i = bombs.Count - 1; i >= 0; i--)
            {
                Rect b = bombs[i];
                b.x -= bombSpeed * dt;
                bombs[i] = b;
                if (bombs[i].x + objectSize < 0)
                    bombs.RemoveAt(i);
            }

            // Player rect for collision
            Rect playerRect = new Rect(
                playerPos.x, playerPos.y,
                playerWidth, playerHeight);

            // Coin collision
            for (int i = coins.Count - 1; i >= 0; i--)
            {
                if (playerRect.Overlaps(coins[i]))
                {
                    coins.RemoveAt(i);
                    GameManager.Instance.CoinCollected();
                }
            }

            // Bomb collision
            for (int i = bombs.Count - 1; i >= 0; i--)
            {
                if (playerRect.Overlaps(bombs[i]))
                {
                    bombs.RemoveAt(i);
                    GameManager.Instance.BombHit();
                }
            }
        }
    }

    void OnGUI()
    {
        if (!enableLegacyGUI) return;
        if (!initialized) return;

        // Draw player — orange body
        GUI.color = new Color(1f, 0.5f, 0f, 1f);
        GUI.DrawTexture(
            new Rect(playerPos.x, playerPos.y,
                     playerWidth, playerHeight),
            Texture2D.whiteTexture);

        // Player eyes — black dots
        GUI.color = Color.black;
        GUI.DrawTexture(
            new Rect(playerPos.x + 7,
                     playerPos.y + 10, 8, 8),
            Texture2D.whiteTexture);
        GUI.DrawTexture(
            new Rect(playerPos.x + 25,
                     playerPos.y + 10, 8, 8),
            Texture2D.whiteTexture);

        // Draw coins — yellow
        foreach (Rect c in coins)
        {
            GUI.color = new Color(1f, 0.85f, 0f, 1f);
            GUI.DrawTexture(c, Texture2D.whiteTexture);
            GUI.color = new Color(0.5f, 0.3f, 0f, 1f);
            GUIStyle s = new GUIStyle(GUI.skin.label);
            s.fontSize = 20;
            s.fontStyle = FontStyle.Bold;
            s.alignment = TextAnchor.MiddleCenter;
            GUI.Label(c, "$", s);
        }

        // Draw bombs — red
        foreach (Rect b in bombs)
        {
            GUI.color = new Color(0.9f, 0.1f, 0.1f, 1f);
            GUI.DrawTexture(b, Texture2D.whiteTexture);
            GUI.color = Color.white;
            GUIStyle s = new GUIStyle(GUI.skin.label);
            s.fontSize = 20;
            s.fontStyle = FontStyle.Bold;
            s.alignment = TextAnchor.MiddleCenter;
            GUI.Label(b, "X", s);
        }

        GUI.color = Color.white;
    }
}
