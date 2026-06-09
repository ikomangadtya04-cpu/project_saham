<<<<<<< HEAD
const ctx = document.getElementById('stockChart');

fetch('/api/grafik')
    .then(response => response.json())
    .then(data => {

        const labels = Object.values(data)[0].label;

        const colors = {
            "UNVR.JK": "#3b82f6",
            "ICBP.JK": "#f59e0b",
            "INDF.JK": "#10b981",
            "MYOR.JK": "#8b5cf6",
            "SIDO.JK": "#ef4444"
        };

        const datasets = Object.keys(data).map(kode => {

            return {

                label: kode.replace(".JK", ""),

                data: data[kode].harga,

                borderColor: colors[kode],

                backgroundColor: "transparent",

                borderWidth: 3,

                pointRadius: 4,

                pointHoverRadius: 6,

                tension: 0.4,

                fill: false

            };

        });

        new Chart(ctx, {

            type: 'line',

            data: {

                labels: labels,

                datasets: datasets

            },

            options: {

                responsive: true,

                interaction: {

                    mode: 'index',

                    intersect: false

                },

                plugins: {

                    legend: {

                        position: 'top'

                    },

                    tooltip: {

                        callbacks: {

                            label: function(context) {

                                return (
                                    ' ' +
                                    context.dataset.label +
                                    ': Rp ' +
                                    context.parsed.y.toLocaleString('id-ID')
                                );

                            }

                        }

                    }

                },

                scales: {

                    y: {

                        ticks: {

                            callback: function(value) {

                                return (
                                    'Rp ' +
                                    value.toLocaleString('id-ID')
                                );

                            }

                        }

                    }

                }

            }

        });

=======
const ctx = document.getElementById('stockChart');

fetch('/api/grafik')
    .then(response => response.json())
    .then(data => {

        const labels = Object.values(data)[0].label;

        const colors = {
            "UNVR.JK": "#3b82f6",
            "ICBP.JK": "#f59e0b",
            "INDF.JK": "#10b981",
            "MYOR.JK": "#8b5cf6",
            "SIDO.JK": "#ef4444"
        };

        const datasets = Object.keys(data).map(kode => {

            return {

                label: kode.replace(".JK", ""),

                data: data[kode].harga,

                borderColor: colors[kode],

                backgroundColor: "transparent",

                borderWidth: 3,

                pointRadius: 4,

                pointHoverRadius: 6,

                tension: 0.4,

                fill: false

            };

        });

        new Chart(ctx, {

            type: 'line',

            data: {

                labels: labels,

                datasets: datasets

            },

            options: {

                responsive: true,

                interaction: {

                    mode: 'index',

                    intersect: false

                },

                plugins: {

                    legend: {

                        position: 'top'

                    },

                    tooltip: {

                        callbacks: {

                            label: function(context) {

                                return (
                                    ' ' +
                                    context.dataset.label +
                                    ': Rp ' +
                                    context.parsed.y.toLocaleString('id-ID')
                                );

                            }

                        }

                    }

                },

                scales: {

                    y: {

                        ticks: {

                            callback: function(value) {

                                return (
                                    'Rp ' +
                                    value.toLocaleString('id-ID')
                                );

                            }

                        }

                    }

                }

            }

        });

>>>>>>> 0c5f50586eb9232c2827a47d290b9af75f69f1c6
    });