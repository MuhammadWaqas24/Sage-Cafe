// ===================================
// SAGE CAFE & GRILL - MAIN.JS
// Client-side JavaScript
// ===================================

// Mobile Navigation Toggle
document.addEventListener('DOMContentLoaded', function() {
    const navToggle = document.querySelector('.nav-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (navToggle) {
        navToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
        });
    }

    // Shopping Cart Management
    const cart = {
        items: [],
        
        addItem(id, name, price) {
            const existingItem = this.items.find(item => item.id === id);
            if (existingItem) {
                existingItem.quantity += 1;
            } else {
                this.items.push({ id, name, price, quantity: 1 });
            }
            this.updateUI();
        },
        
        removeItem(id) {
            this.items = this.items.filter(item => item.id !== id);
            this.updateUI();
        },
        
        updateQuantity(id, quantity) {
            const item = this.items.find(item => item.id === id);
            if (item) {
                item.quantity = Math.max(1, quantity);
                this.updateUI();
            }
        },
        
        getTotal() {
            return this.items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
        },
        
        updateUI() {
            const cartItemsContainer = document.getElementById('cart-items');
            const cartTotal = document.getElementById('cart-total');
            const checkoutBtn = document.getElementById('checkout-btn');
            
            if (!cartItemsContainer) return;
            
            if (this.items.length === 0) {
                cartItemsContainer.innerHTML = '<p class="empty-cart">Your cart is empty</p>';
                checkoutBtn.disabled = true;
            } else {
                cartItemsContainer.innerHTML = this.items.map(item => `
                    <div class="cart-item" data-id="${item.id}">
                        <div class="cart-item-details">
                            <div class="cart-item-info">
                                <h4>${item.name}</h4>
                                <span class="cart-item-price">PKR ${item.price}</span>
                            </div>
                            <div class="cart-item-qty">
                                <button class="qty-btn qty-decrease" data-id="${item.id}">-</button>
                                <span class="qty-display">${item.quantity}</span>
                                <button class="qty-btn qty-increase" data-id="${item.id}">+</button>
                                <button class="remove-btn" data-id="${item.id}" title="Remove">×</button>
                            </div>
                        </div>
                    </div>
                `).join('');
                
                checkoutBtn.disabled = false;
                
                // Attach event listeners to cart buttons
                document.querySelectorAll('.qty-decrease').forEach(btn => {
                    btn.addEventListener('click', () => {
                        const id = btn.dataset.id;
                        const item = this.items.find(i => i.id === id);
                        if (item && item.quantity > 1) {
                            this.updateQuantity(id, item.quantity - 1);
                        }
                    });
                });
                
                document.querySelectorAll('.qty-increase').forEach(btn => {
                    btn.addEventListener('click', () => {
                        const id = btn.dataset.id;
                        const item = this.items.find(i => i.id === id);
                        if (item) {
                            this.updateQuantity(id, item.quantity + 1);
                        }
                    });
                });
                
                document.querySelectorAll('.remove-btn').forEach(btn => {
                    btn.addEventListener('click', () => {
                        this.removeItem(btn.dataset.id);
                    });
                });
            }
            
            if (cartTotal) {
                cartTotal.textContent = `PKR ${this.getTotal()}`;
            }
        },
        
        clear() {
            this.items = [];
            this.updateUI();
        }
    };

    // Add to Cart Buttons
    document.querySelectorAll('.btn-add-to-cart').forEach(btn => {
        btn.addEventListener('click', function() {
            const orderItem = this.closest('.order-item');
            const id = orderItem.dataset.id;
            const name = orderItem.dataset.name;
            const price = parseInt(orderItem.dataset.price);
            
            cart.addItem(id, name, price);
            
            // Visual feedback
            this.textContent = 'Added!';
            this.style.backgroundColor = '#4CAF50';
            setTimeout(() => {
                this.textContent = 'Add to Cart';
                this.style.backgroundColor = '';
            }, 1000);
        });
    });

    // Checkout Modal
    const checkoutBtn = document.getElementById('checkout-btn');
    const checkoutModal = document.getElementById('checkout-modal');
    const successModal = document.getElementById('success-modal');
    const modalClose = document.querySelector('.modal-close');
    const checkoutForm = document.getElementById('checkout-form');
    const closeSuccessBtn = document.getElementById('close-success');
    
    if (checkoutBtn) {
        checkoutBtn.addEventListener('click', function() {
            if (cart.items.length === 0) return;
            
            // Update modal with cart items
            const modalCartItems = document.getElementById('modal-cart-items');
            const modalTotal = document.getElementById('modal-total');
            
            modalCartItems.innerHTML = cart.items.map(item => `
                <div style="display: flex; justify-content: space-between; padding: 0.5rem 0;">
                    <span>${item.name} x ${item.quantity}</span>
                    <span>PKR ${item.price * item.quantity}</span>
                </div>
            `).join('');
            
            modalTotal.textContent = `PKR ${cart.getTotal()}`;
            
            checkoutModal.classList.add('show');
        });
    }
    
    if (modalClose) {
        modalClose.addEventListener('click', function() {
            checkoutModal.classList.remove('show');
        });
    }
    
    // Close modal when clicking outside
    window.addEventListener('click', function(e) {
        if (e.target === checkoutModal) {
            checkoutModal.classList.remove('show');
        }
        if (e.target === successModal) {
            successModal.classList.remove('show');
        }
    });
    
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = {
                name: document.getElementById('customer-name').value,
                phone: document.getElementById('customer-phone').value,
                address: document.getElementById('customer-address').value,
                items: cart.items,
                total: cart.getTotal()
            };
            
            try {
                const response = await fetch('/order', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(formData)
                });
                
                const result = await response.json();
                
                if (result.success) {
                    checkoutModal.classList.remove('show');
                    successModal.classList.add('show');
                    cart.clear();
                    checkoutForm.reset();
                }
            } catch (error) {
                alert('Error placing order. Please try again.');
                console.error('Order error:', error);
            }
        });
    }
    
    if (closeSuccessBtn) {
        closeSuccessBtn.addEventListener('click', function() {
            successModal.classList.remove('show');
        });
    }

    // Review Form
    const reviewForm = document.getElementById('review-form');
    if (reviewForm) {
        reviewForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = {
                name: document.getElementById('review-name').value,
                rating: parseInt(document.querySelector('input[name="rating"]:checked').value),
                comment: document.getElementById('review-comment').value
            };
            
            try {
                const response = await fetch('/reviews', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(formData)
                });
                
                const result = await response.json();
                
                if (result.success) {
                    // Add new review to the list
                    const reviewsContainer = document.getElementById('reviews-container');
                    const newReviewHTML = `
                        <div class="review-card">
                            <div class="review-header">
                                <div class="review-author">
                                    <div class="author-avatar">${result.review.name[0]}</div>
                                    <div>
                                        <h3>${result.review.name}</h3>
                                        <div class="review-rating">
                                            ${'<span class="star filled">★</span>'.repeat(result.review.rating)}
                                            ${'<span class="star">★</span>'.repeat(5 - result.review.rating)}
                                        </div>
                                    </div>
                                </div>
                                <span class="review-date">Just now</span>
                            </div>
                            <p class="review-text">${result.review.comment}</p>
                        </div>
                    `;
                    
                    reviewsContainer.insertAdjacentHTML('afterbegin', newReviewHTML);
                    
                    // Reset form
                    reviewForm.reset();
                    
                    // Show success message
                    alert('Thank you for your review!');
                }
            } catch (error) {
                alert('Error submitting review. Please try again.');
                console.error('Review error:', error);
            }
        });
    }

    // Smooth Scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
});
