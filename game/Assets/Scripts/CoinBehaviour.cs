using UnityEngine;

public class CoinBehaviour : MonoBehaviour
{
    public float speed = 3f;

    void Update()
    {
        transform.Translate(Vector3.left * speed * Time.deltaTime);

        if (transform.position.x < -12f)
            Destroy(gameObject);
    }

    void OnTriggerEnter2D(Collider2D other)
    {
        // Assuming the player character is the one with the Rigidbody2D that triggers this
        if (other.CompareTag("Player") || other.GetComponent<PlayerController>() != null)
        {
            GameManager.Instance.CoinCollected();
            Destroy(gameObject);
        }
    }
}
