using UnityEngine;

/// <summary>
/// CogniMind Module 120 — PlayerController
/// Handles 2D left/right movement and jumping for the coin-collector game.
/// Attach this script to the Player GameObject.
/// </summary>
[RequireComponent(typeof(Rigidbody2D))]
public class PlayerController : MonoBehaviour
{
    [Header("Movement Settings")]
    public float moveSpeed = 5f;
    public float jumpForce = 10f;

    public bool IsGrounded { get { return isGrounded; } }

    private bool isGrounded = false;
    private Rigidbody2D rb;

    private void Awake()
    {
        rb = GetComponent<Rigidbody2D>();
    }

    private void Start()
    {
        transform.position = new Vector3(-4f, -2f, 0f);
        GameObject ground = GameObject.Find("Ground");
        if (ground != null)
        {
            Vector3 groundPos = ground.transform.position;
            groundPos.y = -3f;
            ground.transform.position = groundPos;
        }
    }

    private void Update()
    {
        if ((Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.UpArrow)) && isGrounded) {
            rb.linearVelocity = new Vector2(rb.linearVelocity.x, jumpForce);
        }

        Vector3 pos = transform.position;
        if (pos.y > 2.5f) {
            pos.y = 2.5f;
            transform.position = pos;
            if (rb.linearVelocity.y > 0)
                rb.linearVelocity = new Vector2(rb.linearVelocity.x, 0f);
        }
        if (pos.y < -3f) {
            pos.y = -3f;
            transform.position = pos;
            if (rb.linearVelocity.y < 0)
                rb.linearVelocity = new Vector2(rb.linearVelocity.x, 0f);
            isGrounded = true;
        }
    }

    private void LateUpdate()
    {
        if (Camera.main != null)
        {
            Vector3 camPos = Camera.main.transform.position;
            camPos.y = 0f;
            Camera.main.transform.position = camPos;
        }
    }

    private void FixedUpdate()
    {
        HandleMovement();
    }

    /// <summary>
    /// Reads horizontal axis input and applies velocity directly to Rigidbody2D.
    /// </summary>
    private void HandleMovement()
    {
        float horizontalInput = Input.GetAxisRaw("Horizontal");
        rb.linearVelocity = new Vector2(horizontalInput * moveSpeed, rb.linearVelocity.y);
    }

    void OnCollisionEnter2D(Collision2D col) {
        isGrounded = true;
    }

    void OnCollisionExit2D(Collision2D col) {
        isGrounded = false;
    }
}
