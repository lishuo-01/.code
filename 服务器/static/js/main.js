document.querySelectorAll('.prank-btn').forEach(button => {
    button.addEventListener('click', function() {
        const msg = this.getAttribute('data-msg');
        const choice = this.innerText;

        // 1. 弹出你要求的夸奖
        alert(message = msg);

        // 2. 将数据回传给 Python 后台
        fetch('/api/report', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                choice: choice,
                msg: msg
            })
        });
    });
});